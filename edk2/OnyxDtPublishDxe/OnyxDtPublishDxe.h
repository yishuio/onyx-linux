/** @file
  OnyxDtPublishDxe.h -- shared SEC -> DXE FDT handoff HOB definition.

  UNVERIFIED: host-side implementation preparation only (2026-12-24).
  Not built with EDK2, not run on any device, not integrated into
  onyx.dsc / onyx.fdf. See README.md and STATIC_CHECK.md in this
  directory, and docs/boot-chain/DT_PLATFORM_AUDIT.md (route A),
  DT_ACPI_PUBLICATION_DESIGN.md section 2, HANDOFF_DESIGN.md section 3.

  This header is the single shared definition for both sides:
    - producer: SEC (future batch 2 work) builds a GUID HOB whose data
      is one ONYX_FDT_HANDOFF_HOB and must define its own copy of the
      GUID from ONYX_FDT_HANDOFF_HOB_GUID below;
    - consumer: OnyxDtPublishDxe (DXE) reads it via GetFirstGuidHob().

  Copyright (c) 2026, ONYX-LINUX contributors. SPDX-License-Identifier: BSD-2-Clause-Patent
**/

#ifndef ONYX_DT_PUBLISH_DXE_H_
#define ONYX_DT_PUBLISH_DXE_H_

#include <Uefi.h>

//
// HOB GUID. Newly generated for this project on 2026-12-24 with a
// random version-4 UUID (Python uuid.uuid4()); see README.md for the
// generation record. It intentionally differs from the UniXNU
// entry-argument HOB GUID (DAEE82E6-8090-4E72-BFB9-78C13CD4E359),
// which carries only a UINT64 and cannot express this structure.
//
#define ONYX_FDT_HANDOFF_HOB_GUID \
  { 0xff0fe7a7, 0xc766, 0x4676, { 0x8a, 0x80, 0x9b, 0x12, 0x0b, 0x2c, 0x03, 0x16 } }

extern EFI_GUID  gOnyxFdtHandoffHobGuid;

//
// Structure version. Bump on any layout change; the consumer rejects
// unknown versions (fail-closed) instead of guessing.
//
#define ONYX_FDT_HANDOFF_VERSION  1U

//
// Handoff status written by SEC. Only ACCEPTED may lead to DT
// publication; every other value (including a zero-filled HOB) is a
// rejection. There is no fallback to any static DTB.
//
#define ONYX_FDT_HANDOFF_STATUS_UNKNOWN   0U
#define ONYX_FDT_HANDOFF_STATUS_ACCEPTED  1U
#define ONYX_FDT_HANDOFF_STATUS_REJECTED  2U

//
// Upper bound for the runtime FDT accepted by the DXE consumer.
// The captured runtime FDT is ~846 KiB; 16 MiB leaves generous room
// while still catching a corrupt totalsize before any allocation.
//
#define ONYX_FDT_MAX_SIZE  (16U * 1024U * 1024U)

//
// Extra space added to the published copy so /chosen rewriting and
// the IORT fixup have slack after FdtOpenInto().
//
#define ONYX_FDT_FIXUP_SLACK  (64U * 1024U)

typedef struct {
  UINT32    Version;      ///< ONYX_FDT_HANDOFF_VERSION
  UINT32    Status;       ///< ONYX_FDT_HANDOFF_STATUS_*
  INT32     ResultCode;   ///< Producer detail code; 0 == accepted cleanly.
                          ///< Non-zero with ACCEPTED is inconsistent and
                          ///< the consumer rejects it. Negative values are
                          ///< producer-defined rejection reasons (TBD with
                          ///< the SEC producer; consumer only logs it).
  UINT32    Reserved;     ///< Must be zero in version 1.
  UINT64    FdtAddr;      ///< Physical address of the runtime FDT (x0).
  UINT64    FdtSize;      ///< FDT totalsize as validated by SEC; the
                          ///< consumer requires an exact match with the
                          ///< header totalsize it re-reads.
  UINT64    InitrdStart;  ///< ABL /chosen initrd range, recorded for
  UINT64    InitrdEnd;    ///< diagnosis only. The consumer never adopts
                          ///< this range; it deletes the /chosen
                          ///< properties from the published copy.
} ONYX_FDT_HANDOFF_HOB;

//
// Layout is part of the SEC/DXE contract: 48 bytes, no implicit
// padding beyond the explicit Reserved field.
//
typedef char ONYX_FDT_HANDOFF_HOB_SIZE_ASSERT[
  (sizeof (ONYX_FDT_HANDOFF_HOB) == 48) ? 1 : -1];

#endif // ONYX_DT_PUBLISH_DXE_H_
