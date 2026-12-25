; Bootblock fuer LETZTER SCHNEE: braucht AGA und 2 MB Chip-RAM, laedt das Hauptprogramm nach $5000.
PROGRESS	macro
		move.w	d2,$180(a6)
		endm
		org	0
Boot:		dc.b	'DOS',0
		dc.l	0
		dc.l	880
		move.l	4.w,a6
		move.w	$dff07c,d0		; LISAID: nur AGA meldet $F8 im unteren Byte
		cmp.b	#$f8,d0
		bne.s	.bad
		move.l	322(a6),a0		; ExecBase->MemList: Chip-RAM bis (fast) $200000?
.mem		move.l	(a0),d0
		beq.s	.bad
		btst	#1,15(a0)		; MEMF_CHIP
		beq.s	.next
		cmp.l	#$1f0000,24(a0)		; mh_Upper
		bhs.s	.ok
.next		move.l	d0,a0
		bra.s	.mem
.bad		move.w	#$f00,$dff180		; roter Schirm: kein AGA oder zu wenig Chip-RAM
		bra.s	.bad
.ok		lea	Super(pc),a5
		jsr	-30(a6)			; Supervisor()
Super:		move.w	#$2700,sr
		lea	$dff000,a6
		move.w	#$7fff,d0
		move.w	d0,$9a(a6)
		move.w	d0,$9c(a6)
		move.w	d0,$96(a6)
		move.w	#0,$180(a6)
		lea	$1fff00,sp
		lea	$1ff000,a1
		lea	Boot(pc),a0
		move.l	a1,a2
		move.w	#255,d0
.copy		move.l	(a0)+,(a1)+
		dbf	d0,.copy
		jmp	Go-Boot(a2)
Go:		lea	$5000,a0
		moveq	#1,d2
		move.l	#MAINLEN,d3
		bsr	LoadTracks
		jmp	$5000
		include	"src/loader.i"
