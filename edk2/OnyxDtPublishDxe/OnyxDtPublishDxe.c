/** @file
  OnyxDtPublishDxe.c -- minimal runtime-FDT publication driver (route A).

  UNVERIFIED: host-side implementation preparation only (2026-12-24).
  Not built with EDK2, not run on any device, not integrated into
  onyx.dsc / onyx.fdf. Static host check only; see STATIC_CHECK.md.

  Design basis:
    - docs/boot-chain/DT_PLATFORM_AUDIT.md section 5.2 route A
      (self-built minimal publisher instead of the stock driver);
    - docs/boot-chain/DT_ACPI_PUBLICATION_DESIGN.md section 2
      (runtime FDT is the only source, /chosen sanitisation,
      fail-closed, static DTB never used as the runtime DT);
    - docs/boot-chain/HANDOFF_DESIGN.md section 3 (ownership moves at
      copy time, bootargs whitelist, idempotent IORT fixup).

  Behaviour, in order:
    1. Read the SEC extension HOB (see OnyxDtPublishDxe.h).
    2. Re-validate: version/status/result, FDT magic, header check,
       totalsize exact match and <= 16 MiB, 8-byte alignment.
    3. Allocate pages of a type that survives ExitBootServices,
       copy the FDT there (ownership transfer point).
    4. Sanitise /chosen on the copy only; the original is untouched.
    5. Apply the idempotent UFS CacheCoherency fixup on the copy.
    6. Publish the copy with InstallConfigurationTable() under the
       standard FDT configuration-table GUID.

  Fail-closed contract: any failure logs an "ONYX: dtpublish ..."
  DEBUG marker, frees the copy if one was allocated, and returns an
  error. Nothing is published on failure. This driver deliberately
  has no firmware-variable access, no setup-form handling, and no
  alternative firmware-table branch, and it never falls back to a
  static DTB.

  Copyright (c) 2026, ONYX-LINUX contributors. SPDX-License-Identifier: BSD-2-Clause-Patent
**/

#include <Uefi.h>
#include <Library/DebugLib.h>
#include <Library/FdtLib.h>
#include <Library/HobLib.h>
#include <Library/MemoryAllocationLib.h>
#include <Library/UefiBootServicesTableLib.h>
#include <Guid/Fdt.h>

#include "OnyxDtPublishDxe.h"

EFI_GUID  gOnyxFdtHandoffHobGuid = ONYX_FDT_HANDOFF_HOB_GUID;

//
// /chosen properties that must not reach Linux (design section 2.4):
// the ABL initrd range is never adopted by default, and the seed
// values belong to the Android boot session, not to this one.
//
STATIC CONST CHAR8  *mChosenPropsToDelete[] = {
  "linux,initrd-start",
  "linux,initrd-end",
  "kaslr-seed",
  "rng-seed",
};

//
// bootargs whitelist (HANDOFF_DESIGN.md section 3.3). Anything not
// listed here is dropped, which also excludes every androidboot.*
// parameter and every parameter that could move the handoff surface
// itself (initrd=, dtb=, mem=, ...). Keep this list in sync with
// that document and with scripts/test-handoff-synthetic.py.
//
STATIC CONST CHAR8  *mBootargsWhitelist[] = {
  "console",
  "earlycon",
  "loglevel",
  "ignore_loglevel",
  "quiet",
  "debug",
  "rootwait",
  "rootfstype",
  "init",
  "rdinit",
  "panic",
  "oops",
  "earlyprintk",
  "keep_bootcon",
  "clk_ignore_unused",
  "pd_ignore_unused",
  "regulator_ignore_unused",
  "iommu.passthrough",
  "arm64.nopauth",
  "kasan.mode",
  "nokaslr",
  "kaslr",
};

//
// Written when no whitelisted token survives (or bootargs is absent
// or unparseable): an explicit fallback instead of an empty string,
// whose meaning varies between stub versions.
//
STATIC CONST CHAR8  mBootargsFallback[] = "console=tty0 loglevel=7";

#define ONYX_BOOTARGS_BUFFER_SIZE  1024

STATIC
UINTN
OnyxStrLen (
  IN CONST CHAR8  *String
  )
{
  UINTN  Length;

  Length = 0;
  while (String[Length] != '\0') {
    Length++;
  }

  return Length;
}

STATIC
BOOLEAN
OnyxKeyEquals (
  IN CONST CHAR8  *Token,
  IN UINTN        TokenKeyLength,
  IN CONST CHAR8  *Key
  )
{
  UINTN  Index;

  if (OnyxStrLen (Key) != TokenKeyLength) {
    return FALSE;
  }

  for (Index = 0; Index < TokenKeyLength; Index++) {
    if (Token[Index] != Key[Index]) {
      return FALSE;
    }
  }

  return TRUE;
}

STATIC
BOOLEAN
OnyxKeyWhitelisted (
  IN CONST CHAR8  *Token,
  IN UINTN        TokenKeyLength
  )
{
  UINTN  Index;

  for (Index = 0;
       Index < (sizeof (mBootargsWhitelist) / sizeof (mBootargsWhitelist[0]));
       Index++)
  {
    if (OnyxKeyEquals (Token, TokenKeyLength, mBootargsWhitelist[Index])) {
      return TRUE;
    }
  }

  return FALSE;
}

/**
  Rewrite bootargs in place on the FDT copy by whitelist.

  Skeleton implementation (UNVERIFIED): whitespace tokenisation,
  key match against mBootargsWhitelist, kept tokens rejoined in
  original order. Tokens containing a double quote are dropped
  whole, so a quoted value can never smuggle extra parameters into
  the rejoined string.

  TODO(complete-tokenisation): quote-aware tokenising, single-value
  key last-wins with stable position, and console= multi-value
  ordering exactly as modelled in HANDOFF_DESIGN.md section 3.3 and
  scripts/test-handoff-synthetic.py. Until then duplicates of a
  single-value key are kept as-is, which the kernel resolves as
  last-wins for most parameters but is not yet proven equivalent.

  @param[in,out] Fdt          FDT copy, already opened with slack.
  @param[in]     ChosenOffset Offset of the /chosen node.

  @retval EFI_SUCCESS         bootargs rewritten (or fallback set).
  @retval others              FdtSetProp failed; caller must not publish.
**/
STATIC
EFI_STATUS
OnyxSanitizeBootargs (
  IN OUT VOID   *Fdt,
  IN     INT32  ChosenOffset
  )
{
  CONST CHAR8  *Original;
  INT32        OriginalLength;
  CHAR8        Rewritten[ONYX_BOOTARGS_BUFFER_SIZE];
  UINTN        RewrittenLength;
  UINTN        Cursor;
  UINTN        TokenStart;
  UINTN        TokenEnd;
  UINTN        KeyEnd;
  UINTN        Index;
  BOOLEAN      HasQuote;
  BOOLEAN      Parseable;
  INT32        FdtStatus;

  Original = (CONST CHAR8 *)FdtGetProp (
                              Fdt,
                              ChosenOffset,
                              "bootargs",
                              &OriginalLength
                              );
  RewrittenLength = 0;
  Parseable       = TRUE;

  if ((Original == NULL) || (OriginalLength <= 0)) {
    //
    // Absent or empty: fall through with an empty rewrite so the
    // fallback below is written.
    //
    Original       = "";
    OriginalLength = 1;
  } else if (Original[OriginalLength - 1] != '\0') {
    //
    // Not NUL-terminated within its property length: unparseable,
    // discard the whole string (fail-closed) and use the fallback.
    //
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish bootargs not terminated, using fallback\n"));
    Parseable = FALSE;
  }

  if (Parseable) {
    Cursor = 0;
    while (Original[Cursor] != '\0') {
      while ((Original[Cursor] == ' ') || (Original[Cursor] == '\t')) {
        Cursor++;
      }

      if (Original[Cursor] == '\0') {
        break;
      }

      TokenStart = Cursor;
      HasQuote   = FALSE;
      while ((Original[Cursor] != '\0') &&
             (Original[Cursor] != ' ') &&
             (Original[Cursor] != '\t'))
      {
        if (Original[Cursor] == '"') {
          HasQuote = TRUE;
        }

        Cursor++;
      }

      TokenEnd = Cursor;
      KeyEnd   = TokenStart;
      while ((KeyEnd < TokenEnd) && (Original[KeyEnd] != '=')) {
        KeyEnd++;
      }

      if (HasQuote ||
          !OnyxKeyWhitelisted (&Original[TokenStart], KeyEnd - TokenStart))
      {
        continue;
      }

      //
      // Append "token" plus a separating space when needed. If the
      // whitelist result would overflow the buffer, discard the
      // whole rewrite and use the fallback rather than truncating
      // a token mid-value.
      //
      if (RewrittenLength +
          ((RewrittenLength > 0) ? 1 : 0) +
          (TokenEnd - TokenStart) + 1 > sizeof (Rewritten))
      {
        DEBUG ((DEBUG_ERROR, "ONYX: dtpublish bootargs rewrite overflow, using fallback\n"));
        RewrittenLength = 0;
        break;
      }

      if (RewrittenLength > 0) {
        Rewritten[RewrittenLength++] = ' ';
      }

      for (Index = TokenStart; Index < TokenEnd; Index++) {
        Rewritten[RewrittenLength++] = Original[Index];
      }
    }
  }

  if (RewrittenLength == 0) {
    for (Index = 0; mBootargsFallback[Index] != '\0'; Index++) {
      Rewritten[RewrittenLength++] = mBootargsFallback[Index];
    }
  }

  Rewritten[RewrittenLength] = '\0';

  FdtStatus = FdtSetProp (
                Fdt,
                ChosenOffset,
                "bootargs",
                Rewritten,
                (INT32)(RewrittenLength + 1)
                );
  if (FdtStatus != 0) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish set bootargs failed fdt=%d\n", FdtStatus));
    return EFI_DEVICE_ERROR;
  }

  return EFI_SUCCESS;
}

/**
  Sanitise /chosen on the FDT copy. The original FDT is not touched.

  @retval EFI_SUCCESS  /chosen present and sanitised.
  @retval others       Caller must not publish.
**/
STATIC
EFI_STATUS
OnyxSanitizeChosen (
  IN OUT VOID  *Fdt
  )
{
  INT32       ChosenOffset;
  INT32       FdtStatus;
  UINTN       Index;
  EFI_STATUS  Status;

  ChosenOffset = FdtPathOffset (Fdt, "/chosen");
  if (ChosenOffset < 0) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish no /chosen node fdt=%d\n", ChosenOffset));
    return EFI_NOT_FOUND;
  }

  for (Index = 0;
       Index < (sizeof (mChosenPropsToDelete) / sizeof (mChosenPropsToDelete[0]));
       Index++)
  {
    FdtStatus = FdtDelProp (Fdt, ChosenOffset, mChosenPropsToDelete[Index]);
    if ((FdtStatus != 0) && (FdtStatus != -FDT_ERR_NOTFOUND)) {
      DEBUG ((
        DEBUG_ERROR,
        "ONYX: dtpublish delete %a failed fdt=%d\n",
        mChosenPropsToDelete[Index],
        FdtStatus
        ));
      return EFI_DEVICE_ERROR;
    }
  }

  Status = OnyxSanitizeBootargs (Fdt, ChosenOffset);
  if (EFI_ERROR (Status)) {
    return Status;
  }

  return EFI_SUCCESS;
}

/**
  Idempotent UFS CacheCoherency fixup on the FDT copy.

  IortDtDxe already writes this property into the XBL DT it scans,
  but whether that tree is the same object as the x0 runtime FDT is
  unknown, so the copy is fixed up independently: already 1 is a
  no-op, anything else is (re)written. The value is stored as four
  big-endian bytes written by hand, so no byte-swap library class
  beyond the audited set is needed.

  A missing node is logged and tolerated for now (skeleton);
  TODO(4c-probe): decide from the diagnostic dump whether node
  absence must become a hard failure.

  @retval EFI_SUCCESS  Property is 1, or node absent (logged).
  @retval others       Caller must not publish.
**/
STATIC
EFI_STATUS
OnyxApplyIortFixup (
  IN OUT VOID  *Fdt
  )
{
  INT32        NodeOffset;
  CONST UINT8  *Value;
  INT32        ValueLength;
  INT32        FdtStatus;
  UINT8        OneBigEndian[4];

  NodeOffset = FdtPathOffset (Fdt, "/soc/iort/NAMEDNODE_UFS_95MEM");
  if (NodeOffset < 0) {
    DEBUG ((
      DEBUG_WARN,
      "ONYX: dtpublish iort node absent fdt=%d, fixup skipped\n",
      NodeOffset
      ));
    return EFI_SUCCESS;
  }

  Value = (CONST UINT8 *)FdtGetProp (
                           Fdt,
                           NodeOffset,
                           "CacheCoherency",
                           &ValueLength
                           );
  if ((Value != NULL) && (ValueLength == 4) &&
      (Value[0] == 0) && (Value[1] == 0) &&
      (Value[2] == 0) && (Value[3] == 1))
  {
    DEBUG ((DEBUG_INFO, "ONYX: dtpublish iort CacheCoherency already 1\n"));
    return EFI_SUCCESS;
  }

  OneBigEndian[0] = 0;
  OneBigEndian[1] = 0;
  OneBigEndian[2] = 0;
  OneBigEndian[3] = 1;

  FdtStatus = FdtSetProp (
                Fdt,
                NodeOffset,
                "CacheCoherency",
                OneBigEndian,
                (INT32)sizeof (OneBigEndian)
                );
  if (FdtStatus != 0) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish iort fixup failed fdt=%d\n", FdtStatus));
    return EFI_DEVICE_ERROR;
  }

  DEBUG ((DEBUG_INFO, "ONYX: dtpublish iort CacheCoherency set to 1\n"));
  return EFI_SUCCESS;
}

/**
  Entry point. See the file header for the fail-closed contract.
**/
EFI_STATUS
EFIAPI
OnyxDtPublishDxeEntryPoint (
  IN EFI_HANDLE        ImageHandle,
  IN EFI_SYSTEM_TABLE  *SystemTable
  )
{
  VOID                       *Hob;
  CONST ONYX_FDT_HANDOFF_HOB *Handoff;
  CONST UINT8                *Source;
  UINT32                     TotalSize;
  UINTN                      Pages;
  VOID                       *Copy;
  INT32                      FdtStatus;
  EFI_STATUS                 Status;

  (VOID)ImageHandle;
  (VOID)SystemTable;
  Copy = NULL;

  Hob = GetFirstGuidHob (&gOnyxFdtHandoffHobGuid);
  if (Hob == NULL) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail no handoff hob\n"));
    return EFI_NOT_FOUND;
  }

  if (GET_GUID_HOB_DATA_SIZE (Hob) < sizeof (ONYX_FDT_HANDOFF_HOB)) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail handoff hob too small\n"));
    return EFI_NOT_FOUND;
  }

  Handoff = (CONST ONYX_FDT_HANDOFF_HOB *)GET_GUID_HOB_DATA (Hob);

  if (Handoff->Version != ONYX_FDT_HANDOFF_VERSION) {
    DEBUG ((
      DEBUG_ERROR,
      "ONYX: dtpublish fail handoff version %u\n",
      Handoff->Version
      ));
    return EFI_UNSUPPORTED;
  }

  if ((Handoff->Status != ONYX_FDT_HANDOFF_STATUS_ACCEPTED) ||
      (Handoff->ResultCode != 0))
  {
    DEBUG ((
      DEBUG_ERROR,
      "ONYX: dtpublish fail handoff status %u result %d\n",
      Handoff->Status,
      Handoff->ResultCode
      ));
    return EFI_NOT_FOUND;
  }

  //
  // The recorded ABL initrd range is diagnostic only. It is logged
  // for the probe dump and never adopted; the /chosen properties
  // pointing at it are deleted from the copy below.
  //
  DEBUG ((
    DEBUG_INFO,
    "ONYX: dtpublish handoff fdt 0x%lx size 0x%lx initrd 0x%lx-0x%lx\n",
    Handoff->FdtAddr,
    Handoff->FdtSize,
    Handoff->InitrdStart,
    Handoff->InitrdEnd
    ));

  if ((Handoff->FdtAddr == 0) || ((Handoff->FdtAddr & 0x7) != 0)) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail fdt address 0x%lx\n", Handoff->FdtAddr));
    return EFI_INVALID_PARAMETER;
  }

  if ((Handoff->FdtSize == 0) || (Handoff->FdtSize > ONYX_FDT_MAX_SIZE)) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail fdt size 0x%lx\n", Handoff->FdtSize));
    return EFI_INVALID_PARAMETER;
  }

  //
  // Second validation in DXE (SEC already validated): the memory
  // must still hold the tree the HOB describes. Magic is checked
  // byte-wise (big-endian 0xd00dfeed) before any header field is
  // trusted, then the library header check and an exact totalsize
  // match against the HOB.
  //
  Source = (CONST UINT8 *)(UINTN)Handoff->FdtAddr;
  if ((Source[0] != 0xd0) || (Source[1] != 0x0d) ||
      (Source[2] != 0xfe) || (Source[3] != 0xed))
  {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail fdt magic\n"));
    return EFI_INVALID_PARAMETER;
  }

  FdtStatus = FdtCheckHeader (Source);
  if (FdtStatus != 0) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail fdt header fdt=%d\n", FdtStatus));
    return EFI_INVALID_PARAMETER;
  }

  TotalSize = FdtTotalSize (Source);
  if ((TotalSize == 0) || (TotalSize > ONYX_FDT_MAX_SIZE) ||
      ((UINT64)TotalSize != Handoff->FdtSize))
  {
    DEBUG ((
      DEBUG_ERROR,
      "ONYX: dtpublish fail totalsize %u vs hob 0x%lx\n",
      TotalSize,
      Handoff->FdtSize
      ));
    return EFI_INVALID_PARAMETER;
  }

  //
  // Copy into pages whose type survives ExitBootServices. A plain
  // pool allocation would be boot-services memory and could be
  // recycled under the published pointer; that is exactly the
  // stock-driver contract this route replaces.
  //
  Pages = (UINTN)((TotalSize + ONYX_FDT_FIXUP_SLACK + EFI_PAGE_SIZE - 1) /
                  EFI_PAGE_SIZE);
  //
  // MemoryAllocationLib has no ACPI-reclaim page allocator (its
  // AllocatePages() is boot-services data), so use the boot
  // services table directly. Corrected 2026-12-24 at first EDK2
  // build (11-build-skeleton.log).
  //
  Status = gBS->AllocatePages (
                  AllocateAnyPages,
                  EfiACPIReclaimMemory,
                  Pages,
                  (EFI_PHYSICAL_ADDRESS *)&Copy
                  );
  if (EFI_ERROR (Status) || (Copy == NULL)) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail allocate %u pages %r\n", (UINT32)Pages, Status));
    return EFI_OUT_OF_RESOURCES;
  }

  gBS->CopyMem (Copy, (VOID *)Source, TotalSize);

  FdtStatus = FdtOpenInto (Copy, Copy, (UINT32)(Pages * EFI_PAGE_SIZE));
  if (FdtStatus != 0) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail open-into fdt=%d\n", FdtStatus));
    Status = EFI_DEVICE_ERROR;
    goto Fail;
  }

  Status = OnyxSanitizeChosen (Copy);
  if (EFI_ERROR (Status)) {
    goto Fail;
  }

  Status = OnyxApplyIortFixup (Copy);
  if (EFI_ERROR (Status)) {
    goto Fail;
  }

  FdtStatus = FdtPack (Copy);
  if (FdtStatus != 0) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail pack fdt=%d\n", FdtStatus));
    Status = EFI_DEVICE_ERROR;
    goto Fail;
  }

  //
  // Final self-check of the exact bytes being published.
  //
  FdtStatus = FdtCheckHeader (Copy);
  if ((FdtStatus != 0) ||
      (FdtTotalSize (Copy) == 0) ||
      (FdtTotalSize (Copy) > Pages * EFI_PAGE_SIZE))
  {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail final check fdt=%d\n", FdtStatus));
    Status = EFI_DEVICE_ERROR;
    goto Fail;
  }

  Status = gBS->InstallConfigurationTable (&gFdtTableGuid, Copy);
  if (EFI_ERROR (Status)) {
    DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail install table %r\n", Status));
    goto Fail;
  }

  DEBUG ((
    DEBUG_INFO,
    "ONYX: dtpublish published copy 0x%lx size %u pages %u\n",
    (UINT64)(UINTN)Copy,
    FdtTotalSize (Copy),
    (UINT32)Pages
    ));

  //
  // The copy now belongs to the configuration table; do not free it.
  //
  return EFI_SUCCESS;

Fail:
  if (Copy != NULL) {
    gBS->FreePages ((EFI_PHYSICAL_ADDRESS)(UINTN)Copy, Pages);
  }

  DEBUG ((DEBUG_ERROR, "ONYX: dtpublish fail status %r, nothing published\n", Status));
  return Status;
}
