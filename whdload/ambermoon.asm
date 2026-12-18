;*---------------------------------------------------------------------------
;  :Program.	ambermoon.asm
;  :Contents.	Slave for "Ambermoon"
;  :Author.	Harry/Wepl
;  :History.	18.03.2017
;		01.03.2018 reworked for new kickemu
;			   fixed access fault vbr and inventory
;			   data directory
;		03.03.2018 de104 support added
;			   fast mem enabled
;			   extro intack, rmb wait fixed
;		17.03.2018 loading keymap added
;			   several interrupt acknowledges fixed
;		18.03.2018 buffer for IOCACHE preserved
;			   fastmem size adjusted
;			   gfx distortion on menu exit fixed
;		07.08.2022 use SETKEYBOARD
;			   fix github.com/Pyrdacor/Ambermoon/issues/22
;			   add support for 1.16
;		22.10.2022 add support for 1.17
;		13.04.2023 chipmem 512->576K
;		30.11.2026 add support for 1.22 (all languages: cz/de/en/es/fr/pl)
;			   intro/extro patches for fr/cz/pl/es
;		19.12.2026 add support for Ambermoon Advanced: its fantasy intro
;			   (the one before the fix for the 68060), the patches of
;			   its AM2_CPU are found by whdload/patches.py when the
;			   slave is built (patches_table.i, patches_lists.i)
;  :Requires.	-
;  :Copyright.	Public Domain
;  :Language.	68000 Assembler
;  :Translator.	Barfly V1.131
;  :To Do.
;---------------------------------------------------------------------------*


	INCDIR	Includes:
	INCLUDE	whdload.i
	INCLUDE	whdmacros.i
	INCLUDE	lvo/dos.i

	IFD BARFLY
	OUTPUT	"wart:am/ambermoon/Ambermoon.Slave"
	BOPT	O+				;enable optimizing
	BOPT	OG+				;enable optimizing
	BOPT	ODd-				;disable mul optimizing
	BOPT	ODe-				;disable mul optimizing
	BOPT	w4-				;disable 64k warnings
	SUPER
	ENDC

;============================================================================

CHIPMEMSIZE	= $90000	;size of chip memory
FASTMEMSIZE	= $f0000	;size of fast memory
NUMDRIVES	= 1		;amount of floppy drives to be configured
WPDRIVES	= %0000		;write protection of floppy drives

BLACKSCREEN			;set all initial colors to black
;BOOTBLOCK			;enable _bootblock routine
BOOTDOS				;enable _bootdos routine
;BOOTEARLY			;enable _bootearly routine
CBDOSLOADSEG			;enable _cb_dosLoadSeg routine
;CBDOSREAD			;enable _cb_dosRead routine
;CBKEYBOARD			;enable _cb_keyboard routine
;CACHE				;enable inst/data cache for fast memory with MMU
CACHECHIP			;enable inst cache for chip/fast memory
;CACHECHIPDATA			;enable inst/data cache for chip/fast memory
DEBUG				;add more internal checks
;DISKSONBOOT			;insert disks in floppy drives
;DOSASSIGN			;enable _dos_assign routine
;FONTHEIGHT	= 8		;enable 80 chars per line
HDINIT				;initialize filesystem handler
;HRTMON				;add support for HrtMON
IOCACHE		= 13808		;cache for the filesystem handler (per fh)
MEMFREE	= $100		;location to store free memory counter
;NEEDFPU			;set requirement for a fpu
;POINTERTICKS	= 1		;set mouse speed
SEGTRACKER			;add segment tracker
SETKEYBOARD			;activate host keymap
;SETPATCH			;enable patches from SetPatch 1.38
;SNOOPFS			;trace filesystem handler
;STACKSIZE	= 6000		;increase default stack
;TRDCHANGEDISK			;enable _trd_changedisk routine

;============================================================================

slv_Version	= 18
slv_Flags	= WHDLF_NoError|WHDLF_Examine|WHDLF_EmulTrap
slv_keyexit	= $59	;F10

;============================================================================

	INCDIR	Sources:
	INCLUDE	whdload/kick13.s

;============================================================================

	IFD BARFLY
	IFND	.passchk
	DOSCMD	"WDate  >T:date"
.passchk
	ENDC
	ENDC

slv_CurrentDir	dc.b	"data",0
slv_name	dc.b	"Ambermoon",0
slv_copy	dc.b	"1993 Thalion",0
slv_info	dc.b	"adapted by Harry/Wepl",10
		dc.b	"Version 2.5 (unofficial, 1.22, Advanced) "
	IFD BARFLY
		INCBIN	"T:date"
	ENDC
		dc.b	0
	IFGE slv_Version-17
slv_config	;dc.b	"C5:L:Extro:No,0,1,2"
		dc.b	0
	ENDC
	EVEN

;============================================================================
; like a program from "startup-sequence" executed, full dos process,
; HDINIT is required, this will never called if booted from a diskimage, only
; works in conjunction with the virtual filesystem of HDINIT
; this routine replaces the loading and executing of the startup-sequence
;
; the following example is extensive because it preserves all registers and
; is able to start BCPL programs and programs build by MANX Aztec-C
;
; usually a simpler routine is sufficient, check kick31.asm for an simpler one
;
; D0 = ULONG argument line length, including LF
; D2 = ULONG stack size
; D4 = D0
; A0 = CPTR  argument line
; A1 = APTR  BCPL stack, low end
; A2 = APTR  BCPL
; A4 = APTR  return address, frame (A7+4)
; A5 = BPTR  BCPL
; A6 = BPTR  BCPL
; (SP)       return address
; (4,SP)     stack size
; (8,SP)     previous stack frame -> +4 = A1,A2,A5,A6

	IFD BOOTDOS

_bootdos	lea	(_saveregs,pc),a0
		movem.l	d1-d3/d5-d7/a1-a2/a4-a6,(a0)
		move.l	(a7)+,(11*4,a0)
		move.l	(_resload,pc),a2	;A2 = resload

	;open doslib
		lea	(_dosname,pc),a1
		move.l	(4),a6
		jsr	(_LVOOldOpenLibrary,a6)
		lea	(_dosbase,pc),a0
		move.l	d0,(a0)
		move.l	d0,a6			;A6 = dosbase

	;check version
		lea	(_program,pc),a0	;name
		move.l	#300,d3			;maybe 300 byte aren't enough for version compare...
		move.l	d3,d0			;length
		moveq	#0,d1			;offset
		sub.l	d3,a7
		move.l	a7,a1			;buffer
		jsr	(resload_LoadFileOffset,a2)
		move.l	d3,d0
		move.l	a7,a0
		jsr	(resload_CRC16,a2)
		add.l	d3,a7

		lea	_pl_program_de1,a3
		cmp.w	#$4556,d0		;version 1.01 de
		beq	.versionok
		lea	_pl_program_de4,a3
		cmp.w	#$ed44,d0		;version 1.04/5 de
		beq	.versionok
		lea	_pl_program_en,a3
		cmp.w	#$e1f1,d0		;version 1.16 de/en
		beq	.versionok
		lea	_pl_program_de17,a3
		cmp.w	#$de64,d0		;version 1.17 de
		beq	.versionok
		lea	_pl_program_en,a3
		cmp.w	#$2058,d0		;version 1.07 en
		beq	.versionok
		lea	_pl_program_enx,a3
		cmp.w	#$7c49,d0		;version 1.17 en
		beq	.versionok
		lea	_pl_program_122,a3
		cmp.w	#$a07f,d0		;version 1.22 (all languages)
		beq	.versionok
		pea	TDREASON_WRONGVER
		jmp	(resload_Abort,a2)
.versionok

	;load exe
		lea	(_program,pc),a0
		move.l	a0,d1
		jsr	(_LVOLoadSeg,a6)
		move.l	d0,d7			;D7 = segment
		beq	.program_err

	;patch
		move.l	a3,a0
		move.l	d7,a1
		jsr	(resload_PatchSeg,a2)

	;reserve memory for IOCACHE buffer because game allocates
	;all available memory
		move.l	a6,-(a7)
		move.l	4,a6
		moveq	#2-1,d2
		move.l	d2,d3
.alloc		move.l	#IOCACHE,d0
		moveq	#0,d1
		jsr	(_LVOAllocMem,a6)
		move.l	d0,-(a7)
		moveq	#1,d0
		moveq	#0,d1
		jsr	(_LVOAllocMem,a6)
		dbf	d2,.alloc
.free		move.l	#IOCACHE,d0
		move.l	(a7)+,a1
		jsr	(_LVOFreeMem,a6)
		dbf	d3,.free
		move.l	(a7)+,a6

	IFD DEBUG
	;set debug
		clr.l	-(a7)
		move.l	d7,-(a7)
		pea	WHDLTAG_DBGSEG_SET
		move.l	a7,a0
		jsr	(resload_Control,a2)
		add.w	#12,a7
	ENDC

	IFD SETSEGMENT
	;store loaded segment list in current task
	;to make programs work which autodetach itself
	;but beware, kickstart will crash if the program does not
	;detach and dos will try to UnloadSeg it
		sub.l	a1,a1
		move.l	4,A6
		jsr	(_LVOFindTask,a6)
		move.l	d0,a0
		move.l	(pr_CLI,a0),d0
		asl.l	#2,d0			;BPTR -> APTR
		move.l	d0,a0
		move.l	d7,(cli_Module,a0)
	ENDC

	;call
		move.l	d7,d1
		moveq	#_args_end-_args,d0
		lea	(_args,pc),a0
		bsr	.call

QUIT_AFTER_PROGRAM_EXIT=1

	IFD QUIT_AFTER_PROGRAM_EXIT
		pea	TDREASON_OK
		move.l	(_resload,pc),a2
		jmp	(resload_Abort,a2)
	ELSE
	;remove exe
		move.l	d7,d1
		move.l	(_dosbase,pc),a6
		jsr	(_LVOUnLoadSeg,a6)

	;return to CLI
		moveq	#0,d0
		move.l	(_saverts,pc),-(a7)
		rts
	ENDC

.program_err	jsr	(_LVOIoErr,a6)
		pea	(_program,pc)
		move.l	d0,-(a7)
		pea	TDREASON_DOSREAD
		jmp	(resload_Abort,a2)

; D0 = ULONG arg length
; D1 = BPTR  segment
; A0 = CPTR  arg string

.call		lea	(_callregs,pc),a1
		movem.l	d2-d7/a2-a6,(a1)
		move.l	(a7)+,(11*4,a1)
		move.l	d0,d4
		lsl.l	#2,d1
		move.l	d1,a3
		move.l	a0,a4
	;create longword aligend copy of args
		lea	(_callargs,pc),a1
		move.l	a1,d2
.callca		move.b	(a0)+,(a1)+
		subq.w	#1,d0
		bne	.callca
	;set args
		move.l	(_dosbase,pc),a6
		jsr	(_LVOInput,a6)
		lsl.l	#2,d0		;BPTR -> APTR
		move.l	d0,a0
		lsr.l	#2,d2		;APTR -> BPTR
		move.l	d2,(fh_Buf,a0)
		clr.l	(fh_Pos,a0)
		move.l	d4,(fh_End,a0)
	;call
		move.l	d4,d0
		move.l	a4,a0
		movem.l	(_saveregs,pc),d1-d3/d5-d7/a1-a2/a4-a6
		jsr	(4,a3)
	;return
		movem.l	(_callregs,pc),d2-d7/a2-a6
		move.l	(_callrts,pc),a0
		jmp	(a0)

	IFD SIMPLE_CALL
.call		lsl.l	#2,d1
		move.l	d1,a3
		jmp	(4,a3)
	ENDC

_pl_program_de1	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pl_program_de1x,a0
		bra	_jmp
_pl_program_de1x
		PL_IFC5
		PL_S	$282,6		;don't set game end code
		PL_S	$29e,$3a4-$29e	;run extro
		PL_B	$23f8,2		;game end code 0..2
		PL_ENDIF
		PL_END

_pl_program_de4 PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pl_program_de4x,a0
		bra	_jmp
_pl_program_de4x
		PL_START
		PL_IFC5X 1
		PL_B	$21f0,1		;game end code 0..2
		PL_IFC5X 0
		PL_B	$21f0,2		;game end code 0..2
		PL_ENDIF
		PL_ENDIF
		PL_NEXT _pl_program_new

_pl_program_new	PL_START
	;	PL_BKPT	$df4
	;	PL_S	$206,2		;load keymap
	;	PL_S	$dfe,4		;load keymap
		PL_IFC5
		PL_S	$286,6		;don't set game end code
		PL_S	$2a2,$3a8-$2a2	;run extro
		PL_BKPT	$3cc
		PL_ENDIF
	;	PL_I	$872		;d0 contains chk loop count, >$100 -> CPU
		PL_P	$8be,_intack40
		PL_W	$1158,$4e71	;skip getting vbr
		PL_END

_intack40	move.w	#$40,_custom+intreq
		bra	_intack

_pl_program_en	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pl_program_enx,a0
		bra	_jmp
_pl_program_enx	PL_START
		PL_IFC5X 1
		PL_B	$2024,1		;game end code 0..2
		PL_IFC5X 0
		PL_B	$2024,2		;game end code 0..2
		PL_ENDIF
		PL_ENDIF
		PL_NEXT _pl_program_new

_pl_program_de17
		PL_START
		PL_IFC5X 1
		PL_B	$2468,1		;game end code 0..2
		PL_IFC5X 0
		PL_B	$2468,2		;game end code 0..2
		PL_ENDIF
		PL_ENDIF
		PL_NEXT _pl_program_new

_pl_program_122	PL_START
		PL_P	$90c,_intack40
		PL_W	$1250,$4e71	;skip getting vbr
		PL_END

_program	dc.b	"Ambermoon",0
_args		dc.b	10
_args_end	dc.b	0
	EVEN

	ENDC

;============================================================================
; callback/hook which gets executed after each successful call to dos.LoadSeg
; can also be used instead of _bootdos, requires the presence of
; "startup-sequence"
; if you use diskimages that is the way to patch the executables

; the following example uses a parameter table to patch different executables
; after they get loaded

	IFD CBDOSLOADSEG

; D0 = BSTR name of the loaded program as BCPL string
; D1 = BPTR segment list of the loaded program as BCPL pointer

_cb_dosLoadSeg	lsl.l	#2,d0		;-> APTR
		move.l	d0,a0
		moveq	#0,d0
		move.b	(a0)+,d0	;D0 = name length
	;remove leading path
		move.l	a0,a1
		move.l	d0,d2
.path		move.b	(a1)+,d3
		subq.l	#1,d2
		cmp.b	#":",d3
		beq	.skip
		cmp.b	#"/",d3
		bne	.chk
.skip		move.l	a1,a0		;A0 = name
		move.l	d2,d0		;D0 = name length
.chk		tst.l	d2
		bne	.path
	;get hunk length sum
		move.l	d1,a1		;D1 = segment
		moveq	#0,d2
.add		add.l	a1,a1
		add.l	a1,a1
		add.l	(-4,a1),d2	;D2 = hunks length
		subq.l	#8,d2		;hunk header
		move.l	(a1),a1
		move.l	a1,d7
		bne	.add
	;search patch
		lea	(_cbls_patch,pc),a1
.next		move.l	(a1)+,d3
		movem.w	(a1)+,d4-d5
		beq	.end
		cmp.l	d2,d3		;length match?
		bne	.next
	;compare name
		lea	(_cbls_patch,pc,d4.w),a2
		move.l	a0,a3
		move.l	d0,d6
.cmp		move.b	(a3)+,d7
		cmp.b	#"a",d7
		blo	.l
		cmp.b	#"z",d7
		bhi	.l
		sub.b	#$20,d7
.l		cmp.b	(a2)+,d7
		bne	.next
		subq.l	#1,d6
		bne	.cmp
		tst.b	(a2)
		bne	.next
	;set debug
	IFD DEBUG
		clr.l	-(a7)
		move.l	d1,-(a7)
		pea	WHDLTAG_DBGSEG_SET
		move.l	a7,a0
		move.l	(_resload,pc),a2
		jsr	(resload_Control,a2)
		move.l	(4,a7),d1
		add.w	#12,a7
	ENDC
	;patch
		lea	(_cbls_patch,pc,d5.w),a0
		move.l	d1,a1
		move.l	(_resload,pc),a2
		jsr	(resload_PatchSeg,a2)
	;end
.end		rts

LSPATCH	MACRO
		dc.l	\1		;cumulated size of hunks (not filesize!)
		dc.w	\2-_cbls_patch	;name
		dc.w	\3-_cbls_patch	;patch list
	ENDM

_cbls_patch	LSPATCH	627656,.n_am2_blit,_pde1_am2_blit	;packed
		LSPATCH	447292,.n_am2_blit,_pde1_am2_blit_x	;unpacked
		LSPATCH	627780,.n_am2_blit,_pde4_am2_blit	;packed
		LSPATCH	447356,.n_am2_blit,_pde4_am2_blit_x	;unpacked
		LSPATCH	628308,.n_am2_blit,_pde5_am2_blit	;packed
		LSPATCH	447684,.n_am2_blit,_pde5_am2_blit_x	;unpacked
		LSPATCH	626184,.n_am2_blit,_pen_am2_blit	;packed
		LSPATCH	446952,.n_am2_blit,_pen_am2_blit_x	;unpacked
		LSPATCH	615836,.n_am2_cpu,_pde5_am2_cpu		;packed
		LSPATCH	436288,.n_am2_cpu,_pde5_am2_cpu_x	;unpacked
		LSPATCH	613708,.n_am2_cpu,_pen_am2_cpu		;packed
		LSPATCH	435556,.n_am2_cpu,_pen_am2_cpu_x	;unpacked
		LSPATCH	476032,.n_am2_cpu,_p16_am2_cpu_x	;unpacked
		LSPATCH	736924,.n_intro,_pde4_intro_x		;unpacked
		LSPATCH	736852,.n_intro,_pen_intro_x		;unpacked
		LSPATCH	529640,.n_extro,_pde1_extro		;packed
		LSPATCH	378704,.n_extro,_pde1_extro_x		;unpacked
		LSPATCH	529804,.n_extro,_pde4_extro		;packed
		LSPATCH	378800,.n_extro,_pde4_extro_x		;unpacked
		LSPATCH	527404,.n_extro,_pen_extro		;packed
		LSPATCH	377180,.n_extro,_pen_extro_x		;unpacked
		LSPATCH	305468,.n_fantasy,_pde4en_fantasy	;packed
		LSPATCH	476316,.n_am2_cpu,_p22_am2_cpu_x	;1.22
		LSPATCH	736864,.n_intro,_pfr_intro_x	;fr 1.19-1.22
		LSPATCH	740904,.n_intro,_p22_intro_x	;cz 1.22
		LSPATCH	739344,.n_intro,_p22_intro_x	;pl 1.22
		LSPATCH	739088,.n_intro,_p22_intro_x	;es 1.22
		LSPATCH	378320,.n_extro,_pde1_extro_x	;fr 1.19-1.22
		LSPATCH	388224,.n_extro,_p22_extro_x	;cz 1.22
		LSPATCH	387156,.n_extro,_p22_extro_x	;pl 1.22
		LSPATCH	386760,.n_extro,_p22_extro_x	;es 1.22
		LSPATCH	237880,.n_fantasy,_pde4en_fantasy_x	;unpacked
		LSPATCH	305300,.n_fantasy,_padv_fantasy	;Advanced, packed
		LSPATCH	237780,.n_fantasy,_padv_fantasy_x	;Advanced, unpacked
	;the versions of AM2_CPU of Ambermoon Advanced (whdload/patches.py)
		INCLUDE	patches_table.i
		dc.l	0

	;all upper case!
.n_am2_blit	dc.b	"AM2_BLIT",0
.n_am2_cpu	dc.b	"AM2_CPU",0
.n_intro	dc.b	"AMBERMOON_INTRO",0
.n_extro	dc.b	"AMBERMOON_EXTRO",0
.n_fantasy	dc.b	"FANTASY_INTRO",0
	EVEN

_pde1_am2_blit	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pde1_am2_blit_x,a0
_jmp		move.l	($3c,a7),d0
		lsr.l	#2,d0
		subq.l	#1,d0
		move.l	d0,a1
		move.l	d0,d2
		move.l	_resload,a2
		jsr	(resload_PatchSeg,a2)
	;set debug
	IFD DEBUG
		clr.l	-(a7)
		move.l	d2,-(a7)
		pea	WHDLTAG_DBGSEG_SET
		move.l	a7,a0
		jsr	(resload_Control,a2)
		add.w	#12,a7
	ENDC
		movem.l	(a7)+,d0-a6	;original
		rts			;original
_pde1_am2_blit_x PL_START
		PL_W	$210c2,$4e71	;skip getting vbr
		PL_PS	$2d9e,_f1
		PL_END

_pde4_am2_blit	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pde4_am2_blit_x,a0
		bra	_jmp
_pde4_am2_blit_x PL_START
		PL_W	$2111e,$4e71	;skip getting vbr
		PL_END

_pde5_am2_blit	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pde5_am2_blit_x,a0
		bra	_jmp
_pde5_am2_cpu_x
_pde5_am2_blit_x PL_START
		PL_S	$6e3a,6		;skip ClearMemoryId
		PL_PS	$6e4a,_freememid
		PL_S	$bdba,6		;skip ClearMemoryId
		PL_PS	$bdc4,_freememid
		PL_W	$2124e,$4e71	;skip getting vbr
		PL_AL	$24ea8,IOCACHE	;don't allocate the buffers for IOCACHE
		PL_GA	$24b30,_freemembyid
		PL_END

_pen_am2_blit	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pen_am2_blit_x,a0
		bra	_jmp
_pen_am2_cpu_x
_pen_am2_blit_x	PL_START
		PL_S	$6e3a,6		;skip ClearMemoryId
		PL_PS	$6e4a,_freememid
		PL_S	$bdba,6		;skip ClearMemoryId
		PL_PS	$bdc4,_freememid
		PL_W	$2124e,$4e71	;skip getting vbr
		PL_AL	$24e9a,IOCACHE	;don't allocate the buffers for IOCACHE
		PL_GA	$24b22,_freemembyid
		PL_END

_pde5_am2_cpu	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pde5_am2_cpu_x,a0
		bra	_jmp

_pen_am2_cpu	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pen_am2_cpu_x,a0
		bra	_jmp

_p16_am2_cpu_x	PL_START
		PL_W	$2124e,$4e71	;skip getting vbr
		PL_AL	$24e9a,IOCACHE	;don't allocate the buffers for IOCACHE
		PL_END

_p22_am2_cpu_x	PL_START
		PL_W	$2134a,$4e71	;skip getting vbr
		PL_AL	$24fa6,IOCACHE	;don't allocate the buffers for IOCACHE
		PL_END

_f1		subq.w	#1,d0		;original
		bpl	.1
		moveq	#0,d0		;prevent access fault
.1		mulu.w	#$3c,d0		;original
		rts

_freememid	clr.b	(16,a0)		;original ClearMemoryId
		clr.l	(12,a0)		;original ClearMemoryId
		move.l	(_freemembyid),-(a7)
		rts

_pde4_intro_x	PL_START
		PL_W	$11a,$4e71	;skip getting vbr
		PL_P	$1162,_restgfx
		PL_P	$2842,_intack
		PL_GA	$8f926,_sav6c
		PL_GA	$8f91c,_savint
		PL_GA	$8f91a,_savdma
		PL_GA	$8f91e,_copinit
		PL_GA	$8f922,_actview
		PL_GA	$8f92a,_gfxbase
		PL_END

	;avoid gfx distortion, do it synced and in the correct order
_restgfx	bsr	_waitvb
		move	#$7fff,d0
		lea	_custom,a0
		tst	(intreqr,a0)	;avoid intack check
		move	d0,(intena,a0)
		move	d0,(dmacon,a0)
		move.l	_copinit,a1
		move.l	(a1),(cop1lc,a0)
		tst	(copjmp1,a0)
		move.l	_sav6c,a1
		move.l	(a1),($6c)
		move.l	_savint,a1
		move	(a1),(intena,a0)
		move.l	_savdma,a1
		move	(a1),(dmacon,a0)
		move.l	_actview,a1
		move.l	(a1),a1
		move.l	_gfxbase,a6
		move.l	(a6),a6
		jsr	(-$de,a6)	;LoadView
		rte

_pen_intro_x	PL_START
		PL_W	$11a,$4e71	;skip getting vbr
		PL_P	$1162,_restgfx
		PL_P	$2842,_intack
		PL_GA	$8f8de,_sav6c
		PL_GA	$8f8d4,_savint
		PL_GA	$8f8d2,_savdma
		PL_GA	$8f8d6,_copinit
		PL_GA	$8f8da,_actview
		PL_GA	$8f8e2,_gfxbase
		PL_END

_pfr_intro_x	PL_START
		PL_W	$11a,$4e71	;skip getting vbr
		PL_P	$1162,_restgfx
		PL_P	$2842,_intack
		PL_GA	$8f8ea,_sav6c
		PL_GA	$8f8e0,_savint
		PL_GA	$8f8de,_savdma
		PL_GA	$8f8e2,_copinit
		PL_GA	$8f8e6,_actview
		PL_GA	$8f8ee,_gfxbase
		PL_END

_p22_intro_x	PL_START
		PL_W	$11a,$4e71	;skip getting vbr
		PL_P	$123e,_restgfx
		PL_P	$291c,_intack
		PL_GA	$8d73e,_sav6c
		PL_GA	$8d734,_savint
		PL_GA	$8d732,_savdma
		PL_GA	$8d736,_copinit
		PL_GA	$8d73a,_actview
		PL_GA	$8d742,_gfxbase
		PL_END

_p22_extro_x	PL_START
		PL_W	$10e,$4e71	;skip getting vbr
		PL_P	$fc6,_intack
		PL_P	$fe6,_waitrmb
		PL_END

_pde1_extro	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pde1_extro_x,a0
		bra	_jmp
_pde1_extro_x	PL_START
		PL_P	$ef6,_intack
		PL_P	$f16,_waitrmb
		PL_END

_pde4_extro	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pde4_extro_x,a0
		bra	_jmp
_pde4_extro_x	PL_START
		PL_W	$10e,$4e71	;skip getting vbr
		PL_P	$f4e,_intack
		PL_P	$f6e,_waitrmb
		PL_END

_intack20	move.w	#$20,_custom+intreq
_intack		tst.w	_custom+intreqr
		rte

	;fixes rmb wait for scroller because 'prellt'
_waitrmb	bsr	_waitvb
.w1		btst	#2,$dff016
		beq	.w1
		bsr	_waitvb
.w2		btst	#2,$dff016
		bne	.w2
		bsr	_waitvb
.w3		btst	#2,$dff016
		beq	.w3
		rts

_waitvb		waitvb
		rts

_pen_extro	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pen_extro_x,a0
		bra	_jmp
_pen_extro_x	PL_START
		PL_W	$10e,$4e71	;skip getting vbr
		PL_P	$f64,_intack
		PL_P	$f84,_waitrmb
		PL_END

_pde4en_fantasy	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_pde4en_fantasy_x,a0
		bra	_jmp
_pde4en_fantasy_x PL_START
		PL_W	$fe,$4e71	;skip getting vbr
		PL_P	$ff2,_intack
		PL_P	$1010,_intack20
		PL_END

	;the fantasy intro of Ambermoon Advanced (before the fix for the
	;68060): no vbr, both interrupts end with "move.w #$20,intreq rte"
_padv_fantasy	PL_START
		PL_P	$5e,.jmp	;Imploder
		PL_END
.jmp		lea	_padv_fantasy_x,a0
		bra	_jmp
_padv_fantasy_x	PL_START
		PL_P	$f92,_intack20
		PL_P	$fb4,_intack20
		PL_END

	;the versions of AM2_CPU of Ambermoon Advanced (whdload/patches.py)
		INCLUDE	patches_lists.i

	ENDC

;============================================================================

	CNOP 0,4
_saveregs	dx.l	11
_saverts	dx.l	1
_dosbase	dx.l	1
_callregs	dx.l	11
_callrts	dx.l	1
_callargs	dx.b	208

_freemembyid	dx.l	1

_copinit	dx.l	1
_sav6c		dx.l	1
_savint		dx.l	1
_savdma		dx.l	1
_actview	dx.l	1
_gfxbase	dx.l	1

;============================================================================

	EVEN

