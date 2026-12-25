; ===========================================================================
;  Titelbild (HAM8) mit Sprite-Menue
; ===========================================================================
ShowTitle:	bsr	BeamOff
		move.w	#$01a0,$96(a6)		; Bitplanes, Copper, Sprites aus
		lea	P_TITLE,a0
		lea	WORK,a1
		move.l	#U_TITLE,d0
		bsr	Depack
		lea	WORK+81920,a0		; 64 HAM-Grundfarben
		move.w	#133-1,d0
		bsr	SetCols
		lea	.mcol(pc),a0
		moveq	#8-1,d0
		bsr	SetCols
		nop
		lea	TCop+TC_SPR+2,a0	; Menue: 4 Sprites nebeneinander
		move.l	#MenuSpr,d0
		moveq	#3,d1
.s		swap	d0
		move.w	d0,(a0)
		swap	d0
		move.w	d0,4(a0)
		add.l	#16+72*16+16,d0
		addq.l	#8,a0
		dbf	d1,.s
		move.l	#NullSpr,d0
		moveq	#3,d1
.n		swap	d0
		move.w	d0,(a0)
		swap	d0
		move.w	d0,4(a0)
		addq.l	#8,a0
		dbf	d1,.n
		lea	TxtNone,a0
		bsr	MenuText
		bsr	BeamOff
		move.l	#TCop,$80(a6)
		move.w	d0,$88(a6)
		move.w	#$83e0,$96(a6)
		rts
.mcol		dc.w	$106,$4040,$182,$ffc,$184,$102,$186,$ffc,$18a,$ffc,$18c,$102,$18e,$ffc,$106,$0040

SetCols:	move.w	(a0)+,d1		; Folge (Register,Wert) in die Hardware, d0 = Anzahl-1
		move.w	(a0)+,0(a6,d1.w)
		dbf	d0,SetCols
		rts
BeamOff:	bsr	Beam			; auf den unsichtbaren Bereich warten
		cmp.w	#302,d0
		blt	BeamOff
		rts

DrawMenu:	lea	TxtMenu,a0
		bsr	MenuText
		move.w	Menu,d0			; Pfeil vor die gewaehlte Zeile
		mulu	#12*16,d0
		lea	MenuSpr+16,a1
		add.w	d0,a1
		moveq	#'*',d0
		bra	MenuChr

; a0 = Text, Zeilen durch 10 getrennt, 0 = Ende; 32 Zeichen je Zeile
MenuText:	lea	MenuSpr,a1
		moveq	#3,d1
		move.w	#$80+118,d2
.h		move.w	d2,d0
		lsr.w	#1,d0
		or.w	#$d2<<8,d0
		move.w	d0,(a1)			; Position 1. Doppelwort, Steuerwort im 2.
		move.w	d2,d0
		and.w	#1,d0
		or.w	#((($d2+72)&255)<<8)|2,d0
		move.w	d0,8(a1)
		lea	16(a1),a2
		move.w	#72*4-1,d0
.c		clr.l	(a2)+
		dbf	d0,.c
		lea	16+72*16+16(a1),a1
		add.w	#64,d2
		dbf	d1,.h
		lea	MenuSpr+16,a1
		moveq	#0,d3			; Spalte
.t		moveq	#0,d0
		move.b	(a0)+,d0
		beq	.e
		cmp.b	#10,d0
		bne	.g
		lea	12*16(a1),a1
		moveq	#0,d3
		bra	.t
.g		move.w	d3,d4
		lsr.w	#3,d4
		mulu	#16+72*16+16,d4
		lea	0(a1,d4.l),a2
		move.w	d3,d4
		and.w	#7,d4
		add.w	d4,a2
		addq.w	#1,d3
		exg	a1,a2
		move.l	a2,-(sp)
		bsr	MenuChr
		move.l	(sp)+,a1
		bra	.t
.e		rts
MenuChr:	lea	FontMap,a3		; d0 = Zeichen, a1 = Ziel: Farbe 1 + Schatten (Plane 2)
		move.b	0(a3,d0.w),d0
		lsl.w	#3,d0
		lea	Font8,a3
		add.w	d0,a3
		moveq	#7,d1
.r		move.b	(a3)+,d2
		or.b	d2,(a1)
		move.b	d2,d4
		lsr.b	#1,d4
		or.b	d2,d4
		or.b	d4,8(a1)
		or.b	d4,24(a1)
		lea	16(a1),a1
		dbf	d1,.r
		rts

LoadProgress:	movem.l	d0-d1/a0,-(sp)		; Balken am unteren Rand waechst mit jeder Spur
		addq.w	#1,LdCnt
		moveq	#0,d0
		move.w	LdCnt,d0
		mulu	#148,d0
		divu	#DISKTRACKS,d0
		add.w	#$3c,d0
		or.w	#1,d0
		lea	TCop+TC_BAR,a0
		move.b	d0,9(a0)
		move.w	#$d42,6(a0)
		cmp.w	#DISKTRACKS,LdCnt
		blt	.x
		clr.w	6(a0)
.x		movem.l	(sp)+,d0-d1/a0
		rts
