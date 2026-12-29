/** @file
  OnyxHandoff.c -- SEC FDT handoff guard (producer side).

  UNVERIFIED (2026-12-24): host-side build only, never run on a
  device. Original ONYX-LINUX implementation of the semantics in
  docs/boot-chain/PATCH_0008_ALIGNMENT.md section 2.1. Known
  deviations from the UniXNU 0008 guard it replaces: no
  DescribeHolder stub, no unused magic macro, and the 512-byte
  rounding is documented as rounding (not a sector-multiple
  requirement). Static MemoryMap regions are used; whether they
  match the real ABL placement on onyx is unknown until a
  separately authorised RAM-only probe.

  Copyright (c) 2026, ONYX-LINUX contributors.
  SPDX-License-Identifier: BSD-2-Clause-Patent
**/

#include <PiPei.h>
#include <Library/BaseMemoryLib.h>
#include <Library/DebugLib.h>
#include <Library/FdtLib.h>
#include <Library/MemoryMapLib.h>

#include "OnyxHandoff.h"

//
// libfdt full-tree check, compiled into BaseFdtLib (fdt_check.c)
// but not declared by FdtLib.h.
//
INT32
fdt_check_full (
  IN CONST VOID  *Fdt,
  IN UINTN       BufSize
  );

#define ONYX_MAX_OWNER_REGIONS  16
#define ONYX_FDT_HEADER_SIZE    40

typedef struct {
  UINT64    Base;
  UINT64    Length;
} ONYX_REGION;

STATIC
BOOLEAN
OnyxNameEquals (
  IN CONST CHAR8  *Name,
  IN CONST CHAR8  *Expected
  )
{
  UINTN  Index;

  for (Index = 0; Expected[Index] != '\0'; Index++) {
    if (Name[Index] != Expected[Index]) {
      return FALSE;
    }
  }

  return Name[Index] == '\0';
}

STATIC
UINTN
OnyxCollectOwnerRegions (
  OUT ONYX_REGION  *Regions
  )
{
  EFI_MEMORY_REGION_DESCRIPTOR  *Map;
  UINT8                         Count;
  UINTN                         Index;
  UINTN                         Found;

  Map   = NULL;
  Count = 0;
  GetMemoryMap (&Map, &Count);
  if (Map == NULL) {
    return 0;
  }

  Found = 0;
  for (Index = 0; Index < Count; Index++) {
    if (Map[Index].MemoryType != EfiReservedMemoryType) {
      continue;
    }

    if (!OnyxNameEquals (Map[Index].Name, "Kernel") &&
        !OnyxNameEquals (Map[Index].Name, "XBL_DT"))
    {
      continue;
    }

    if (Found < ONYX_MAX_OWNER_REGIONS) {
      Regions[Found].Base   = Map[Index].Address;
      Regions[Found].Length = Map[Index].Length;
      Found++;
    }
  }

  return Found;
}

//
// TRUE iff [Base, Base+Length) lies wholly inside one owner region,
// with overflow rejected. Length 0 is never contained.
//
STATIC
BOOLEAN
OnyxRangeContained (
  IN CONST ONYX_REGION  *Regions,
  IN UINTN              RegionCount,
  IN UINT64             Base,
  IN UINT64             Length
  )
{
  UINTN   Index;
  UINT64  End;

  if ((Length == 0) || (Base > MAX_UINT64 - Length)) {
    return FALSE;
  }

  End = Base + Length;
  for (Index = 0; Index < RegionCount; Index++) {
    if ((Base >= Regions[Index].Base) &&
        (End <= Regions[Index].Base + Regions[Index].Length) &&
        (Regions[Index].Base + Regions[Index].Length >= Regions[Index].Base))
    {
      return TRUE;
    }
  }

  return FALSE;
}

STATIC
BOOLEAN
OnyxRangesOverlap (
  IN UINT64  BaseA,
  IN UINT64  LengthA,
  IN UINT64  BaseB,
  IN UINT64  LengthB
  )
{
  return (BaseA < BaseB + LengthB) && (BaseB < BaseA + LengthA);
}

//
// Read a big-endian 32- or 64-bit /chosen cell. Returns FALSE when
// the property is absent or has any other length.
//
STATIC
BOOLEAN
OnyxReadChosenU64 (
  IN  CONST VOID   *Fdt,
  IN  INT32        ChosenOffset,
  IN  CONST CHAR8  *Name,
  OUT UINT64       *Value
  )
{
  CONST UINT8  *Prop;
  INT32        Length;
  UINTN        Index;
  UINT64       Accumulator;

  Prop = (CONST UINT8 *)FdtGetProp (Fdt, ChosenOffset, Name, &Length);
  if ((Prop == NULL) || ((Length != 4) && (Length != 8))) {
    return FALSE;
  }

  Accumulator = 0;
  for (Index = 0; Index < (UINTN)Length; Index++) {
    Accumulator = (Accumulator << 8) | Prop[Index];
  }

  *Value = Accumulator;
  return TRUE;
}

EFI_STATUS
OnyxValidateFdtHandoff (
  IN  UINT64               Arg0,
  OUT ONYX_HANDOFF_RESULT  *Result
  )
{
  ONYX_REGION  Regions[ONYX_MAX_OWNER_REGIONS];
  UINTN        RegionCount;
  CONST VOID   *Fdt;
  UINT32       TotalSize;
  INT32        ChosenOffset;
  UINT64       InitrdStart;
  UINT64       InitrdEnd;
  UINT64       InitrdEndRounded;

  ZeroMem (Result, sizeof (*Result));

  if ((Arg0 == 0) || ((Arg0 & 0x7) != 0)) {
    Result->ResultCode = ONYX_HANDOFF_ERR_ARG_INVALID;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject arg0=0x%lx invalid\n", Arg0));
    return EFI_INVALID_PARAMETER;
  }

  //
  // Ownership before dereference: the header bytes must be inside
  // a single Kernel/XBL_DT reserved region before Arg0 is read.
  //
  RegionCount = OnyxCollectOwnerRegions (Regions);
  if (!OnyxRangeContained (Regions, RegionCount, Arg0, ONYX_FDT_HEADER_SIZE)) {
    Result->ResultCode = ONYX_HANDOFF_ERR_NOT_OWNED;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject arg0=0x%lx not in Kernel/XBL_DT\n", Arg0));
    return EFI_SECURITY_VIOLATION;
  }

  Fdt = (CONST VOID *)(UINTN)Arg0;
  if (FdtCheckHeader (Fdt) != 0) {
    Result->ResultCode = ONYX_HANDOFF_ERR_FDT_INVALID;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject fdt header\n"));
    return EFI_INVALID_PARAMETER;
  }

  TotalSize = FdtTotalSize (Fdt);
  if ((TotalSize < ONYX_FDT_HEADER_SIZE) || (TotalSize > ONYX_FDT_MAX_SIZE)) {
    Result->ResultCode = ONYX_HANDOFF_ERR_FDT_INVALID;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject totalsize %u\n", TotalSize));
    return EFI_INVALID_PARAMETER;
  }

  if (!OnyxRangeContained (Regions, RegionCount, Arg0, TotalSize)) {
    Result->ResultCode = ONYX_HANDOFF_ERR_RANGE_INVALID;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject fdt range escapes owner region\n"));
    return EFI_SECURITY_VIOLATION;
  }

  if (fdt_check_full (Fdt, TotalSize) != 0) {
    Result->ResultCode = ONYX_HANDOFF_ERR_FDT_INVALID;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject fdt full check\n"));
    return EFI_INVALID_PARAMETER;
  }

  ChosenOffset = FdtPathOffset (Fdt, "/chosen");
  if ((ChosenOffset < 0) ||
      !OnyxReadChosenU64 (Fdt, ChosenOffset, "linux,initrd-start", &InitrdStart) ||
      !OnyxReadChosenU64 (Fdt, ChosenOffset, "linux,initrd-end", &InitrdEnd))
  {
    //
    // Fail-closed core: no initrd range, no acceptance. Whether
    // the real ABL handoff carries one is unknown until probe.
    //
    Result->ResultCode = ONYX_HANDOFF_ERR_INITRD_MISSING;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject initrd range missing\n"));
    return EFI_NOT_FOUND;
  }

  if ((InitrdStart == 0) || (InitrdEnd <= InitrdStart) ||
      (InitrdEnd > MAX_UINT64 - 511))
  {
    Result->ResultCode = ONYX_HANDOFF_ERR_RANGE_INVALID;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject initrd range 0x%lx-0x%lx\n", InitrdStart, InitrdEnd));
    return EFI_INVALID_PARAMETER;
  }

  //
  // The recorded end may not be sector aligned; validate the
  // 512-byte rounded-up end for containment (tail is never written
  // by this guard).
  //
  InitrdEndRounded = (InitrdEnd + 511) & ~(UINT64)511;
  if (!OnyxRangeContained (
         Regions,
         RegionCount,
         InitrdStart,
         InitrdEndRounded - InitrdStart
         ))
  {
    Result->ResultCode = ONYX_HANDOFF_ERR_RANGE_INVALID;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject initrd escapes owner region\n"));
    return EFI_SECURITY_VIOLATION;
  }

  if (OnyxRangesOverlap (Arg0, TotalSize, InitrdStart, InitrdEndRounded - InitrdStart)) {
    Result->ResultCode = ONYX_HANDOFF_ERR_RANGE_INVALID;
    DEBUG ((DEBUG_ERROR, "ONYX: handoff reject fdt/initrd overlap\n"));
    return EFI_INVALID_PARAMETER;
  }

  Result->FdtAddress         = Arg0;
  Result->FdtSize            = TotalSize;
  Result->InitrdStart        = InitrdStart;
  Result->InitrdEnd          = InitrdEnd;
  Result->InitrdEndRounded512 = InitrdEndRounded;
  Result->ResultCode         = ONYX_HANDOFF_OK;
  DEBUG ((
    DEBUG_ERROR,
    "ONYX: handoff accepted; FDT 0x%lx size 0x%lx initrd 0x%lx-0x%lx\n",
    Arg0,
    (UINT64)TotalSize,
    InitrdStart,
    InitrdEnd
    ));
  return EFI_SUCCESS;
}
