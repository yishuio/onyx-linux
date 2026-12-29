/** @file
  OnyxHandoff.h -- SEC producer side of the onyx FDT handoff.

  UNVERIFIED (2026-12-24): host-side build only, never run on a
  device. Implements the guard semantics recorded in
  docs/boot-chain/PATCH_0008_ALIGNMENT.md section 2.1 (ownership
  before dereference, initrd required, single-region containment,
  512-byte end rounding) as original ONYX-LINUX code, and publishes
  the 48-byte HOB defined by the DXE consumer
  (edk2/OnyxDtPublishDxe/OnyxDtPublishDxe.h, integration section 10
  of docs/boot-chain/SEC_ARG0_PIPELINE.md). The HOB layout and GUID
  below MUST stay byte-identical to the consumer definition.

  Copyright (c) 2026, ONYX-LINUX contributors.
  SPDX-License-Identifier: BSD-2-Clause-Patent
**/

#ifndef ONYX_HANDOFF_H_
#define ONYX_HANDOFF_H_

#include <Uefi.h>

//
// HOB GUID, identical to ONYX_FDT_HANDOFF_HOB_GUID in the consumer
// header (ff0fe7a7-c766-4676-8a80-9b120b2c0316). Note: the 0005
// draft patch carried different trailing bytes; the consumer
// definition wins (see SEC_ARG0_PIPELINE.md section 10).
//
#define ONYX_FDT_HANDOFF_HOB_GUID \
  { 0xff0fe7a7, 0xc766, 0x4676, { 0x8a, 0x80, 0x9b, 0x12, 0x0b, 0x2c, 0x03, 0x16 } }

#define ONYX_FDT_HANDOFF_VERSION          1U
#define ONYX_FDT_HANDOFF_STATUS_UNKNOWN   0U
#define ONYX_FDT_HANDOFF_STATUS_ACCEPTED  1U
#define ONYX_FDT_HANDOFF_STATUS_REJECTED  2U
#define ONYX_FDT_MAX_SIZE                 (16U * 1024U * 1024U)

//
// Producer detail codes stored in HOB ResultCode. 0 == accepted;
// negative == rejection reason (consumer only logs it).
//
#define ONYX_HANDOFF_OK                 0
#define ONYX_HANDOFF_ERR_ARG_INVALID    (-1)  // Arg0 zero / unaligned
#define ONYX_HANDOFF_ERR_NOT_OWNED      (-2)  // outside Kernel/XBL_DT
#define ONYX_HANDOFF_ERR_FDT_INVALID    (-3)  // header/full check/size
#define ONYX_HANDOFF_ERR_INITRD_MISSING (-4)  // /chosen has no range
#define ONYX_HANDOFF_ERR_RANGE_INVALID  (-5)  // containment/overlap

typedef struct {
  UINT32    Version;
  UINT32    Status;
  INT32     ResultCode;
  UINT32    Reserved;
  UINT64    FdtAddr;
  UINT64    FdtSize;
  UINT64    InitrdStart;
  UINT64    InitrdEnd;
} ONYX_FDT_HANDOFF_HOB;

typedef char ONYX_FDT_HANDOFF_HOB_SIZE_ASSERT[
  (sizeof (ONYX_FDT_HANDOFF_HOB) == 48) ? 1 : -1];

typedef struct {
  UINT64    FdtAddress;
  UINT64    FdtSize;
  UINT64    InitrdStart;
  UINT64    InitrdEnd;            // raw /chosen end
  UINT64    InitrdEndRounded512;  // validated rounded end (internal)
  INT32     ResultCode;           // ONYX_HANDOFF_* detail code
} ONYX_HANDOFF_RESULT;

/**
  Validate the ABL handoff pointed to by Arg0 (entry x0).

  Ownership before dereference: Arg0's FDT header must lie inside a
  single static Kernel/XBL_DT reserved region before any byte at
  Arg0 is read. On success Result is filled and EFI_SUCCESS
  returned; on any failure Result is zeroed except ResultCode and
  an error status is returned. Never allocates, never writes to
  the FDT/initrd memory (validate-only; ownership retention is a
  later batch).
**/
EFI_STATUS
OnyxValidateFdtHandoff (
  IN  UINT64               Arg0,
  OUT ONYX_HANDOFF_RESULT  *Result
  );

#endif // ONYX_HANDOFF_H_
