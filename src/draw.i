; ===========================================================================
;  Bildaufbau: Copperliste, Sprites, Partikel, Anzeige
; ===========================================================================
StartStage:	bsr	BeamOff
		move.w	#$01a0,$96(a6)
		move.w	#0,$180(a6)
		move.w	Opp,d0
		lea	.st(pc),a0
		move.l	0(a0,d0.w*4),a0
		lea	WORK,a1
		move.l	#U_ST0,d0
		bsr	Depack
		lea	.cl(pc),a4		; vier Copperlisten aus der Vorlage: je zwei normal und "Todesschnitt"
		moveq	#0,d7
.c4		move.l	(a4)+,a3
		lea	CopTempl,a0
		move.l	a3,a1
		move.w	#COPLEN/4-1,d0
.c		move.l	(a0)+,(a1)+
		dbf	d0,.c
		move.w	d7,d0
		lsr.w	#1,d0
		bsr	ApplyTab
		movem.l	d7/a4,-(sp)
		bsr	Portraits
		movem.l	(sp)+,d7/a4
		addq.w	#1,d7
		cmp.w	#4,d7
		blt	.c4
		lea	PalSugi,a0
		moveq	#0,d0
		bsr	LoadPal
		move.w	Opp,d0
		lsl.w	#6,d0
		lea	PalRon0,a0
		add.w	d0,a0
		moveq	#$20,d0
		bsr	LoadPal
		move.w	#$1060|$4000,$106(a6)	; Bank 64-79 weiss: Trefferblitz
		lea	$180(a6),a0
		lea	.fl(pc),a1
		moveq	#15,d0
.w		move.w	(a1)+,(a0)+
		dbf	d0,.w
		lea	REFLP,a0		; Spiegel- und KO-Palette
		moveq	#70-1,d0
		bsr	SetCols
		clr.w	TextOn
		clr.w	TextSt
		clr.l	ProjAdr
		clr.l	ProjAdr+4
		move.l	#Dots,DotEnd
		lea	Bursts,a0
		move.w	#NBURST*3-1,d0
.b		clr.l	(a0)+
		dbf	d0,.b
		move.w	#1,Mode
		clr.w	CurBuf
		move.l	#COPA,CurCop
		bsr	NewRound
		bsr	BuildCop
		bsr	BeamOff
		move.l	#COPA,$80(a6)
		move.w	d0,$88(a6)
		move.w	#$83e0,$96(a6)
		move.w	VbiCnt,LastVbi
		rts
.st		dc.l	P_ST0,P_ST1,P_ST2
.cl		dc.l	COPA,COPB,COPC,COPD
.fl		dc.w	$fff,$99a,$cba,$dcb,$fed,$bbc,$dde,$fff,$d99,$fff,$fff,$fff,$fff,$fff,$fff,$fff

; a0 = 16 Farben (hi,lo), d0 = Registerversatz: Bank 1 (Farben 32-63)
LoadPal:	lea	$180(a6),a1
		add.w	d0,a1
		moveq	#15,d1
.l		move.w	#$1060|$2000,$106(a6)
		move.w	(a0)+,(a1)
		move.w	#$1260|$2000,$106(a6)
		move.w	(a0)+,(a1)+
		dbf	d1,.l
		move.w	#$1060,$106(a6)
		rts

; Farbtabelle d0 (0 normal, 1 KO) in Copperliste a3
ApplyTab:	movem.l	d0-d2/a0-a2,-(sp)
		lea	PAL0,a0
		lea	TAB,a1
		tst.w	d0
		beq	.n
		lea	PALKO,a0
		lea	TABKO,a1
.n		lea	CO_INIT(a3),a2
		moveq	#66,d1
.p		move.l	(a0)+,(a2)+
		dbf	d1,.p
		lea	LineOfs,a0
		move.w	#LINES-1,d1
.l		move.w	(a0)+,d2
		lea	20(a3,d2.w),a2
		rept	12
		move.l	(a1)+,(a2)+
		endr
		dbf	d1,.l
		movem.l	(sp)+,d0-d2/a0-a2
		rts

; Portraets in der Anzeigezeile: Sprites 0/1 links, 2/3 rechts, Rest leer
Portraits:	lea	CO_PORT(a3),a1
		lea	Frames+FR_PORT*16,a0
		move.w	#$a0+2,d3
		bsr	.pair
		lea	Frames+(NFR*3+FR_PORT)*16,a0
		move.w	#$a0+262-40,d3
		bsr	.pair
		moveq	#3,d1
.z		move.l	#NullSpr,d0
		move.w	d0,6(a1)
		swap	d0
		move.w	d0,2(a1)
		clr.w	10(a1)
		clr.w	14(a1)
		lea	16(a1),a1
		dbf	d1,.z
		lea	CO_SPR0(a3),a1		; waehrend des Vertical Blank leere Sprites
		moveq	#7,d1
.y		move.l	#NullSpr,d0
		move.w	d0,6(a1)
		swap	d0
		move.w	d0,2(a1)
		addq.l	#8,a1
		dbf	d1,.y
		rts
.pair		move.l	8(a0),d0
		move.w	2(a0),d2		; Zeilen
		moveq	#0,d4
.q		move.w	d0,6(a1)
		swap	d0
		move.w	d0,2(a1)
		swap	d0
		move.w	d3,d1
		lsr.w	#1,d1
		or.w	#(TOP+1)<<8,d1
		move.w	d1,10(a1)
		move.w	d2,d1
		add.w	#TOP+1,d1
		lsl.w	#8,d1
		or.w	d4,d1
		move.w	d3,d5
		and.w	#1,d5
		or.w	d5,d1
		move.w	d1,14(a1)
		lea	16(a1),a1
		move.w	d2,d1
		addq.w	#1,d1
		lsl.w	#4,d1
		ext.l	d1
		add.l	d1,d0
		eor.w	#$80,d4			; zweites Sprite gekoppelt
		bne	.q
		rts

; ===========================================================================
;  Copperliste fuer den aktuellen Spielzustand bauen
; ===========================================================================
BuildCop:	move.l	CurCop,a3
		tst.w	KoFx			; rote Welt: die beiden anderen Listen, kein Umfaerben noetig
		beq	.same
		add.l	#COPC-COPA,a3
		move.l	a3,CurCop
.same		moveq	#0,d0			; Erschuetterung, klingt ab
		tst.w	Shake
		beq	.ns
		subq.w	#1,Shake
		move.w	Shake,d0
		lsl.w	#2,d0
		btst	#0,Frame+1
		beq	.ns
		neg.w	d0
.ns		move.w	d0,ShakeV
		addq.w	#1,Cloud		; Wolken ziehen: 1/4 Pixel je Bild
		cmp.w	#304*4,Cloud
		blt	.cl
		clr.w	Cloud
.cl		addq.w	#2,WaveT
; --- 1. Scrollwert jeder Zeile in Viertelpixeln
		move.w	CamX,d6
		lsl.w	#2,d6
		move.w	ShakeV,d5
		lea	FACB,a0
		lea	FACF,a1
		lea	MODEB,a2
		lea	SB,a4
		lea	SF,a5
		moveq	#0,d7
.y		move.w	d6,d0
		mulu	(a0)+,d0
		lsr.l	#8,d0
		move.w	(a2)+,d1
		beq	.m0
		subq.w	#1,d1
		bne	.m2
		add.w	Cloud,d0
		cmp.w	#304*4,d0
		blt	.m0
		sub.w	#304*4,d0
		bra	.m0
.m2		move.w	d7,d1			; Wellen wiegen sich gegenlaeufig
		mulu	#37,d1
		add.w	WaveT,d1
		and.w	#255,d1
		lea	sintab,a6
		move.w	0(a6,d1.w*2),d1
		asr.w	#3,d1
		add.w	#16,d1
		add.w	d1,d0
.m0		tst.w	KoFx			; Schockwelle durch das ganze Bild
		beq	.nk
		move.w	Frame,d1
		mulu	#9,d1
		add.w	d7,d1
		add.w	d7,d1
		add.w	d7,d1
		and.w	#255,d1
		lea	sintab,a6
		move.w	0(a6,d1.w*2),d1
		muls	PTime,d1
		asr.l	#8,d1
		asr.w	#2,d1
		add.w	d1,d0
.nk		add.w	d5,d0
		bpl	.p1
		moveq	#0,d0
.p1		cmp.w	#300*4,d0
		ble	.p2
		move.w	#300*4,d0
.p2		move.w	d0,(a4)+
		move.w	(a1)+,d1
		beq	.f0
		mulu	d6,d1
		lsr.l	#8,d1
		add.w	d5,d1
		bpl	.f0
		moveq	#0,d1
.f0		move.w	d1,(a5)+
		addq.w	#1,d7
		cmp.w	#LINES,d7
		blt	.y
; --- 2. Feinscroll und Modulos je Zeile
		lea	LineOfs,a2
		lea	SB,a4
		lea	SF,a5
		lea	Con1Tab,a1
		lea	LineTrash,a6		; "Zeile -1"
		moveq	#0,d4
		moveq	#0,d5
		move.w	#LINES-1,d7
.l		move.w	(a4)+,d0
		subq.w	#1,d0
		move.w	d0,d1
		and.w	#127,d0
		move.w	0(a1,d0.w*2),d2
		lsl.w	#4,d2
		asr.w	#5,d1
		and.w	#$fffc,d1
		move.w	(a5)+,d0
		subq.w	#1,d0
		move.w	d0,d3
		and.w	#127,d0
		or.w	0(a1,d0.w*2),d2
		asr.w	#5,d3
		and.w	#$fffc,d3
		neg.w	d4
		add.w	d1,d4
		add.w	#BROW-40,d4
		move.w	d4,10(a6)
		neg.w	d5
		add.w	d3,d5
		add.w	#FROW-40,d5
		move.w	d5,6(a6)
		move.w	d1,d4
		move.w	d3,d5
		move.w	(a2)+,d0
		lea	0(a3,d0.w),a6
		move.w	d2,14(a6)
		dbf	d7,.l
		lea	$dff000,a6
		move.w	SB,d0			; Startadressen
		subq.w	#1,d0
		asr.w	#5,d0
		and.w	#$fffc,d0
		ext.l	d0
		add.l	#BP,d0
		move.w	SF,d1
		subq.w	#1,d1
		asr.w	#5,d1
		and.w	#$fffc,d1
		ext.l	d1
		add.l	#FP,d1
		lea	CO_BPL(a3),a0
		moveq	#3,d7
.b		move.w	d1,6(a0)
		swap	d1
		move.w	d1,2(a0)
		swap	d1
		move.w	d0,14(a0)
		swap	d0
		move.w	d0,10(a0)
		swap	d0
		add.l	#80,d0
		add.l	#84,d1
		lea	16(a0),a0
		dbf	d7,.b
; --- 3. Kaempfer: Lage der Sprites
		lea	Fighter1,a5
		bsr	Place
		lea	Fighter2,a5
		bsr	Place
		bsr	Splits
		lea	CO_SPR1(a3),a1		; wer angreift, steht vorn (Sprites 0-3)
		lea	CO_SPR2(a3),a2
		moveq	#0,d7
		lea	Fighter1,a5
		tst.w	Front
		beq	.f1
		lea	Fighter2,a5
.f1		bsr	PutFighter
		moveq	#4,d7
		lea	Fighter2,a5
		tst.w	Front
		beq	PutFighter
		lea	Fighter1,a5
		bra	PutFighter

Place:		move.w	f_x(a5),d0
		sub.w	CamX,d0
		move.w	ShakeV,d1
		asr.w	#2,d1
		sub.w	d1,d0
		move.w	d0,f_sx(a5)
		move.w	f_char(a5),d1
		add.w	d1,d1
		add.w	f_face(a5),d1
		mulu	#NFR,d1
		add.w	f_frame(a5),d1
		lsl.w	#4,d1
		lea	Frames,a0
		add.w	d1,a0
		move.w	(a0)+,f_cols(a5)
		move.w	(a0)+,f_rows(a5)
		add.w	(a0)+,d0
		move.w	d0,f_left(a5)
		move.w	#FEET,d1
		sub.w	f_h(a5),d1
		sub.w	(a0)+,d1
		move.w	d1,f_top(a5)
		move.l	(a0)+,f_dat(a5)
		move.l	(a0)+,f_ext(a5)
		rts

; Palettengrenze je Zeile: Mitte zwischen den Silhouetten
Splits:		move.l	#Fighter1,FrontF
		tst.w	Front
		beq	.ff
		move.l	#Fighter2,FrontF
.ff		lea	Fighter1,a4		; a4 = linker, a5 = rechter Kaempfer
		lea	Fighter2,a5
		moveq	#$22,d5
		moveq	#$33,d6
		tst.w	f_flash(a4)
		beq	.f1
		moveq	#$44,d5
.f1		tst.w	f_flash(a5)
		beq	.f2
		moveq	#$44,d6
.f2		tst.w	KoFx
		beq	.f3
		moveq	#$66,d5
		moveq	#$66,d6
.f3		move.w	f_sx(a4),d0
		cmp.w	f_sx(a5),d0
		ble	.o
		exg	a4,a5
		exg	d5,d6
.o		lea	LineOfs+HUDL*2,a2
		moveq	#HUDL,d7
		move.l	f_ext(a4),a0
		move.l	f_ext(a5),a1
.l		moveq	#0,d4			; Bit 0: linker, Bit 1: rechter in der Zeile
		move.w	d7,d0
		sub.w	f_top(a4),d0
		cmp.w	f_rows(a4),d0
		bhs	.nl
		cmp.b	#$80,0(a0,d0.w*2)	; Zeile ohne Kleidungsfarben
		beq	.nl
		addq.w	#1,d4
		tst.w	f_face(a4)
		bne	.lm
		move.b	1(a0,d0.w*2),d1
		ext.w	d1
		bra	.lg
.lm		move.b	0(a0,d0.w*2),d1
		ext.w	d1
		neg.w	d1
.lg		add.w	f_sx(a4),d1		; rechte Kante des linken
.nl		move.w	d7,d0
		sub.w	f_top(a5),d0
		cmp.w	f_rows(a5),d0
		bhs	.nr
		cmp.b	#$80,0(a1,d0.w*2)
		beq	.nr
		addq.w	#2,d4
		tst.w	f_face(a5)
		bne	.rm
		move.b	0(a1,d0.w*2),d2
		ext.w	d2
		bra	.rg
.rm		move.b	1(a1,d0.w*2),d2
		ext.w	d2
		neg.w	d2
.rg		add.w	f_sx(a5),d2		; linke Kante des rechten
.nr		subq.w	#1,d4
		bmi	.w
		beq	.ol
		subq.w	#1,d4
		beq	.or
		cmp.w	d2,d1			; Ueberlappung: der Vordere behaelt seine Farben ganz
		blt	.mid
		move.l	a4,d0
		cmp.l	FrontF,d0
		beq	.lf
		move.w	d2,d1
		subq.w	#2,d1
		bra	.w
.lf		addq.w	#2,d1
		bra	.w
.mid		add.w	d2,d1
		asr.w	#1,d1
		bra	.w
.ol		add.w	#24,d1
		bra	.w
.or		move.w	d2,d1
		sub.w	#24,d1
.w		add.w	#160-SPLITADJ,d1
		asr.w	#1,d1
		cmp.w	#$49,d1
		bge	.c1
		moveq	#$49,d1
.c1		cmp.w	#$d9,d1
		ble	.c2
		move.w	#$d9,d1
.c2		or.w	#1,d1
		move.w	(a2)+,d0
		lea	0(a3,d0.w),a6
		move.b	d1,69(a6)
		move.w	d5,18(a6)
		move.w	d6,74(a6)
		addq.w	#1,d7
		cmp.w	#192,d7
		blt	.l
		lea	$dff000,a6
		rts
SPLITADJ	equ	6

; a5 = Kaempfer, d7 = erstes Sprite (0/4), a1 = Block SPR1, a2 = Block SPR2 (laufen weiter)
PutFighter:	moveq	#0,d6			; Spalte
		move.l	f_dat(a5),d5
.col		cmp.w	f_cols(a5),d6
		bge	.none
		move.w	d6,d3
		lsl.w	#6,d3
		add.w	f_left(a5),d3
		add.w	#$a0,d3
		bmi	.none
		cmp.w	#$1c0,d3
		bge	.none
		moveq	#0,d4			; Kopplungsbit
.spr		move.w	f_top(a5),d0
		move.w	d0,d1
		add.w	f_rows(a5),d1		; Ende
		cmp.w	#192,d1
		ble	.e
		move.w	#192,d1
.e		moveq	#0,d2
		cmp.w	#HUDL,d0
		bge	.t
		moveq	#HUDL,d2		; oben abschneiden
		sub.w	d0,d2
		lsl.w	#4,d2
		moveq	#HUDL,d0
.t		add.l	d5,d2
		move.w	d2,6(a1)
		swap	d2
		move.w	d2,2(a1)
		add.w	#TOP,d0
		add.w	#TOP,d1
		move.w	d0,d2
		lsl.w	#8,d2
		move.w	d3,-(sp)
		lsr.w	#1,d3
		move.b	d3,d2
		move.w	d2,10(a1)
		move.b	d3,3(a2)		; Spiegelung: gleiche Spalte, Zeilen 194-215
		move.b	#TOP+194,2(a2)
		move.w	(sp)+,d3
		move.w	d3,d2
		and.w	#1,d2
		or.w	d4,d2
		move.w	d2,-(sp)
		btst	#8,d0
		beq	.v1
		addq.w	#4,d2
.v1		btst	#8,d1
		beq	.v2
		addq.w	#2,d2
.v2		lsl.w	#8,d1
		or.w	d1,d2
		move.w	d2,14(a1)
		move.w	(sp)+,d2
		or.w	#(((TOP+216)&255)<<8)|2,d2
		move.w	d2,6(a2)
		bsr	Reflect
		lea	16(a1),a1
		addq.l	#8,a2
		moveq	#0,d0
		move.w	f_rows(a5),d0
		addq.w	#1,d0
		lsl.w	#4,d0
		add.l	d0,d5
		addq.w	#1,d7
		eor.w	#$80,d4
		bne	.spr
.nx		addq.w	#1,d6
		cmp.w	#2,d6
		blt	.col
		rts
.none		moveq	#1,d0
.z		move.l	#NullSpr,d1
		move.w	d1,6(a1)
		swap	d1
		move.w	d1,2(a1)
		clr.w	10(a1)
		clr.w	14(a1)
		clr.w	2(a2)
		clr.w	6(a2)
		lea	16(a1),a1
		addq.l	#8,a2
		addq.w	#1,d7
		dbf	d0,.z
		moveq	#0,d0
		move.w	f_rows(a5),d0
		addq.w	#1,d0
		lsl.w	#5,d0
		add.l	d0,d5
		bra	.nx

; Spiegelbild auf nassem Boden: der Copper setzt je Zeile den Sprite-Zeiger rueckwaerts (jede 2. Zeile)
; d5 = Daten, d7 = Sprite
Reflect:	movem.l	d0-d4/a0-a2,-(sp)
		move.w	LineOfs+193*2,d0
		lea	70(a3,d0.w),a0		; erstes MOVE SPR0PTL, Wert
		lea	0(a0,d7.w*4),a0
		move.w	#190,d0			; Quellzeile auf dem Schirm
		sub.w	f_top(a5),d0
		move.w	f_rows(a5),d3
		moveq	#0,d1
		lea	sintab,a1
		moveq	#21,d2
.l		move.w	d1,d4			; Kraeuselung
		mulu	#46,d4
		add.w	WaveT,d4
		add.w	WaveT,d4
		and.w	#255,d4
		move.w	0(a1,d4.w*2),d4
		asr.w	#6,d4
		add.w	d0,d4
		cmp.w	d3,d4
		blo	.ok
		move.w	d3,d4			; Leerzeile hinter den Daten
.ok		lsl.w	#4,d4
		add.w	d5,d4
		move.w	d4,(a0)
		lea	100(a0),a0		; Blocklaenge der Spiegelzeilen
		subq.w	#2,d0
		addq.w	#1,d1
		dbf	d2,.l
		movem.l	(sp)+,d0-d4/a0-a2
		rts

; ===========================================================================
;  Alles, was in die Bitplanes geht (laeuft im Vertical Blank)
; ===========================================================================
DrawAll:	move.w	CamX,d0			; Lage der Haeuserebene
		mulu	#MIDFAC,d0
		lsr.l	#8,d0
		move.w	d0,CamF
		move.l	DotEnd,a1		; Partikel rueckwaerts entfernen
.r		cmp.l	#Dots,a1
		beq	.rd
		lea	-20(a1),a1
		move.l	a1,a2
		move.l	(a2)+,a0
		move.w	(a2)+,(a0)
		move.w	(a2)+,84(a0)
		move.w	(a2)+,168(a0)
		move.w	(a2)+,252(a0)
		move.w	(a2)+,336(a0)
		move.w	(a2)+,420(a0)
		move.w	(a2)+,504(a0)
		move.w	(a2)+,588(a0)
		bra	.r
.rd		lea	ProjAdr+4,a4		; Klingenwellen entfernen
		lea	ProjSave+6*128,a0
		bsr	ProjBack
		lea	ProjAdr,a4
		lea	ProjSave,a0
		bsr	ProjBack
		bsr	DoText
		lea	Proj,a3
		lea	ProjAdr,a4
		lea	ProjSave,a1
		bsr	ProjDraw
		lea	Proj+p_SIZE,a3
		lea	ProjAdr+4,a4
		lea	ProjSave+6*128,a1
		bsr	ProjDraw
		bsr	BlitWait
		bsr	Shadows
; --- Schneeflocken (Farbe 15), dann Funken
		lea	Dots,a1
		lea	Flakes,a4
		moveq	#NFLAKES-1,d7
.fl		move.w	(a4)+,d0
		lsr.w	#5,d0
		sub.w	CamX,d0
		bpl	.f1
		add.w	#320,d0
.f1		move.w	(a4)+,d1
		lsr.w	#5,d1
		addq.l	#4,a4
		moveq	#15,d2
		move.w	#$c000,d3
		btst	#0,d7
		beq	.f2
		move.w	#$8000,d3
.f2		bsr	PutDot
		dbf	d7,.fl
		lea	Bursts,a4
		moveq	#NBURST-1,d7
.bu		tst.w	8(a4)
		beq	.b1
		move.w	(a4),d0
		lsr.w	#5,d0
		sub.w	CamX,d0
		move.w	2(a4),d1
		asr.w	#5,d1
		move.w	10(a4),d2
		move.w	#$c000,d3
		bsr	PutDot
.b1		lea	12(a4),a4
		dbf	d7,.bu
		move.l	a1,DotEnd
		bra	DrawHud

; d0 = x, d1 = y (Bildschirm), d2 = Farbe, d3 = Maske; a1 = Sicherung
PutDot:		cmp.w	#286,d0
		bhi	.x
		cmp.w	#HUDL,d1
		blt	.x
		cmp.w	#STRIP-2,d1
		bgt	.x
		cmp.w	#HOR-1,d1
		beq	.x			; nicht ueber die Zonengrenze
		bgt	.low
		add.w	CamF,d0			; Mittelzone scrollt mit den Haeusern
.low		mulu	#FROW,d1
		add.l	#FP,d1
		move.l	d1,a0
		move.w	d0,d1
		lsr.w	#3,d1
		add.w	d1,a0
		and.w	#7,d0
		lsr.w	d0,d3
		move.w	d3,d6
		not.w	d6
		move.l	a0,(a1)+
		moveq	#1,d5
.row		moveq	#3,d4
		move.w	d2,d1
.pl		move.w	(a0),d0
		move.w	d0,(a1)+
		lsr.w	#1,d1
		bcs	.set
		and.w	d6,d0
		bra	.st
.set		or.w	d3,d0
.st		move.w	d0,(a0)
		lea	84(a0),a0
		dbf	d4,.pl
		dbf	d5,.row
.x		rts

InitFlakes:	lea	Flakes,a2
		moveq	#NFLAKES-1,d7
.f		bsr	Rnd
		mulu	#320*32,d0
		swap	d0
		move.w	d0,(a2)+
		bsr	Rnd
		mulu	#168*32,d0
		swap	d0
		add.w	#28*32,d0
		move.w	d0,(a2)+
		bsr	Rnd
		and.w	#31,d0
		sub.w	#34,d0
		move.w	d0,(a2)+
		bsr	Rnd
		and.w	#31,d0
		add.w	#16,d0
		move.w	d0,(a2)+
		dbf	d7,.f
		rts
FlakeMove:	move.w	WaveT,d3		; Boeen
		lsr.w	#1,d3
		and.w	#255,d3
		lea	sintab,a0
		move.w	0(a0,d3.w*2),d3
		asr.w	#3,d3
		lea	Flakes,a0
		moveq	#NFLAKES-1,d7
.f		move.w	(a0),d0
		add.w	4(a0),d0
		add.w	d3,d0
		bpl	.a
		add.w	#320*32,d0
.a		cmp.w	#320*32,d0
		blt	.b
		sub.w	#320*32,d0
.b		move.w	d0,(a0)
		move.w	2(a0),d0
		add.w	6(a0),d0
		cmp.w	#196*32,d0
		blt	.c
		move.w	#28*32,d0
.c		move.w	d0,2(a0)
		addq.l	#8,a0
		dbf	d7,.f
		rts

; --- Schatten: Schachbrett, das jedes Bild umspringt -> wirkt bei 50 Hz durchscheinend
Shadows:	lea	FP+186*FROW,a0
		moveq	#8,d0
.c		moveq	#10,d1
.c1		clr.l	(a0)+
		dbf	d1,.c1
		lea	FROW-44(a0),a0
		dbf	d0,.c
		lea	Fighter1,a5
		bsr	.one
		lea	Fighter2,a5
.one		move.w	f_h(a5),d6
		lsr.w	#2,d6
		lea	.w(pc),a2
		lea	FP+186*FROW,a0
		moveq	#8,d7
.r		moveq	#0,d1
		move.b	(a2)+,d1
		cmp.w	#S_LIE,f_state(a5)
		bne	.nl
		add.w	d1,d1
.nl		sub.w	d6,d1
		ble	.n
		move.w	f_sx(a5),d0
		move.w	d0,d2
		sub.w	d1,d0
		add.w	d2,d1
		cmp.w	#287,d0
		bgt	.n
		tst.w	d1
		bmi	.n
		tst.w	d0
		bpl	.p
		moveq	#0,d0
.p		cmp.w	#287,d1
		ble	.q
		move.w	#287,d1
.q		move.l	#$aaaaaaaa,d2
		move.w	Frame,d3
		add.w	d7,d3
		btst	#0,d3
		beq	.e
		lsr.l	#1,d2
.e		move.w	d0,d3			; Langwort-Masken
		and.w	#31,d3
		moveq	#-1,d4
		lsr.l	d3,d4
		move.w	d1,d3
		and.w	#31,d3
		move.l	#$80000000,d5
		asr.l	d3,d5
		lsr.w	#5,d0
		lsr.w	#5,d1
		sub.w	d0,d1
		lea	0(a0,d0.w*4),a1
		and.l	d2,d4
		and.l	d2,d5
		subq.w	#1,d1
		bpl	.m
		and.l	d5,d4
		or.l	d4,(a1)
		bra	.n
.m		or.l	d4,(a1)+
		bra	.k1
.k		or.l	d2,(a1)+
.k1		dbf	d1,.k
		or.l	d5,(a1)
.n		lea	FROW(a0),a0
		dbf	d7,.r
		rts
.w		dc.b	16,24,29,32,33,32,29,24,16
		even

; --- Klingenwellen: 32x32 als Blitter-Objekt im vorderen Playfield
ProjBack:	tst.l	(a4)
		beq	.x
		bsr	BlitWait
		move.l	#$09f00000,$40(a6)
		move.l	#$ffffffff,$44(a6)
		move.l	a0,$50(a6)
		move.l	(a4),$54(a6)
		move.w	#0,$64(a6)
		move.w	#84-6,$66(a6)
		move.w	#(128<<6)|3,$58(a6)
		clr.l	(a4)
.x		rts
ProjDraw:	tst.w	p_on(a3)
		beq	.x
		move.w	p_x(a3),d0
		sub.w	CamX,d0
		add.w	CamF,d0
		sub.w	#16,d0
		bmi	.x
		cmp.w	#620,d0
		bgt	.x
		move.w	d0,d1
		lsr.w	#4,d1
		add.w	d1,d1
		lea	FP+(FEET-BALLH-16)*FROW,a0
		add.w	d1,a0
		move.l	a0,(a4)
		bsr	BlitWait
		move.l	#$09f00000,$40(a6)	; Hintergrund sichern
		move.l	#$ffffffff,$44(a6)
		move.l	a0,$50(a6)
		move.l	a1,$54(a6)
		move.w	#84-6,$64(a6)
		move.w	#0,$66(a6)
		move.w	#(128<<6)|3,$58(a6)
		move.w	p_kind(a3),d1
		add.w	d1,d1
		tst.l	p_vx(a3)
		bpl	.r
		addq.w	#1,d1
.r		add.w	d1,d1
		btst	#2,p_anim+1(a3)
		beq	.a
		addq.w	#1,d1
.a		mulu	#1536,d1
		add.l	#DATA+O_WAVE,d1
		and.w	#15,d0
		ror.w	#4,d0
		bsr	BlitWait
		move.w	d0,$42(a6)
		or.w	#$0fca,d0
		move.w	d0,$40(a6)
		move.l	d1,$4c(a6)		; B = Bild
		add.l	#768,d1
		move.l	d1,$50(a6)		; A = Maske
		move.l	a0,$48(a6)
		move.l	a0,$54(a6)
		move.w	#84-6,$60(a6)
		move.w	#0,$62(a6)
		move.w	#0,$64(a6)
		move.w	#84-6,$66(a6)
		move.w	#(128<<6)|3,$58(a6)
.x		rts

; --- Schriftzuege 256x40: einmal zeichnen, einmal zurueckholen
TEXTY		equ	50
; Auf vier Bilder verteilt (zurueckholen, sichern, 2 Planes, 2 Planes), damit kein Bild zu lang wird
DoText:		move.w	TextSt,d0
		bne	.draw
		move.w	TextId,d0
		cmp.w	TextOn,d0
		beq	.x
		tst.w	TextOn
		beq	.save
		clr.w	TextOn
		bsr	BlitWait
		move.l	#$09f00000,$40(a6)
		move.l	#$ffffffff,$44(a6)
		move.l	#TextSave,$50(a6)
		move.l	TextAdr,$54(a6)
		move.w	#0,$64(a6)
		move.w	#84-34,$66(a6)
		move.w	#(160<<6)|17,$58(a6)
		rts
.save		move.w	d0,TextOn
		move.w	#1,TextSt
		move.w	CamF,d1
		add.w	#16,d1
		move.w	d1,TextX
		lsr.w	#4,d1
		add.w	d1,d1
		lea	FP+TEXTY*FROW,a0
		add.w	d1,a0
		move.l	a0,TextAdr
		bsr	BlitWait
		move.l	#$09f00000,$40(a6)
		move.l	#$ffffffff,$44(a6)
		move.l	a0,$50(a6)
		move.l	#TextSave,$54(a6)
		move.w	#84-34,$64(a6)
		move.w	#0,$66(a6)
		move.w	#(160<<6)|17,$58(a6)
		rts
.draw		move.l	TextAdr,a0
		move.w	TextX,d2
		moveq	#3,d3
		moveq	#2,d6			; Schluss nach Plane 1
		cmp.w	#1,d0
		beq	.d1
		moveq	#1,d3
		moveq	#0,d6
		lea	168(a0),a0
		clr.w	TextSt
		bra	.d2
.d1		move.w	#2,TextSt
.d2		move.w	TextOn,d0
		subq.w	#1,d0
		moveq	#13,d4			; hell, der letzte Schnitt in Blutrot
		cmp.w	#4,d0
		bne	.h
		moveq	#14,d4
.h		tst.w	d6
		bne	.h2
		lsr.w	#2,d4
.h2		mulu	#34*80,d0
		add.l	#DATA+O_TXT,d0
		and.w	#15,d2
		ror.w	#4,d2
.pl		moveq	#$0a,d5			; Minterm je Plane: Fuellung = B, Kontur (Farbe 1) = A&~B
		cmp.w	#3,d3
		bne	.k
		or.w	#$30,d5
.k		lsr.w	#1,d4
		bcc	.k2
		or.w	#$c0,d5
.k2		or.w	d2,d5
		or.w	#$0f00,d5
		bsr	BlitWait
		move.w	d5,$40(a6)
		move.w	d2,$42(a6)
		move.l	d0,$4c(a6)
		move.l	d0,d1
		add.l	#34*40,d1
		move.l	d1,$50(a6)
		move.l	a0,$48(a6)
		move.l	a0,$54(a6)
		move.w	#FROW-34,$60(a6)
		move.w	#0,$62(a6)
		move.w	#0,$64(a6)
		move.w	#FROW-34,$66(a6)
		move.w	#(40<<6)|17,$58(a6)
		lea	84(a0),a0
		subq.w	#1,d3
		cmp.w	d6,d3
		bge	.pl
.x		rts
TextSt:		dc.w	0
TextX:		dc.w	0

; ===========================================================================
;  Anzeige: Balken, Namen, Zeit, Siege (oberste 28 Zeilen des vorderen Playfields)
; ===========================================================================
DrawHud:	tst.w	HudDirty
		beq	.nd
		tst.w	TextSt			; nicht im selben Bild wie ein Schriftzug
		bne	.nd
		move.w	TextId,d0
		cmp.w	TextOn,d0
		bne	.nd
		clr.w	HudDirty
		bsr	HudInit
.nd		lea	Fighter1,a5
		lea	FP+4*FROW+4,a0
		moveq	#0,d7
		bsr	Bar
		lea	Fighter2,a5
		lea	FP+4*FROW+20,a0
		moveq	#1,d7
		bsr	Bar
		move.w	TimeSec,d0
		cmp.w	TimeShown,d0
		beq	.x
		move.w	d0,TimeShown
		ext.l	d0
		divu	#10,d0
		lea	FP+3*FROW+17,a0
		bsr	.dig
		swap	d0
		lea	FP+3*FROW+18,a0
.dig		move.w	d0,d1
		mulu	#12,d1
		lea	Digits,a1
		add.w	d1,a1
		moveq	#0,d3			; Schatten der Vorzeile
		moveq	#11,d2
.dl		move.b	(a1)+,d1
		move.b	d1,d4
		or.b	d3,d4
		move.b	d4,(a0)			; Farbe 13 hell, 1 Schatten
		move.b	d1,168(a0)
		move.b	d1,252(a0)
		move.b	d1,d3
		lsr.b	#1,d3
		lea	FROW(a0),a0
		dbf	d2,.dl
.x		rts

HudInit:	lea	FP,a0
		move.w	#28*84-1,d0
.c		clr.l	(a0)+
		dbf	d0,.c
		moveq	#2,d1			; Rahmenlinien Farbe 6 = %0110
		lea	FP+3*FROW,a0
		bsr	.fr
		lea	FP+10*FROW,a0
		bsr	.fr
		move.w	#-1,TimeShown
		moveq	#-1,d0
		move.l	d0,Fighter1+f_drawn
		move.l	d0,Fighter2+f_drawn
		lea	NameA,a0
		lea	FP+13*FROW+4,a1
		moveq	#13,d2
		bsr	Str
		lea	NameB0,a0		; Name rechtsbuendig
		move.w	Opp,d0
		beq	.n
		lea	NameB1,a0
		subq.w	#1,d0
		beq	.n
		lea	NameB2,a0
.n		move.l	a0,a2
		lea	FP+13*FROW+32,a1
.l		tst.b	(a2)+
		beq	.o
		subq.l	#1,a1
		bra	.l
.o		bsr	Str
		move.w	Fighter1+f_wins,d3	; gewonnene Runden
		lea	FP+13*FROW+15,a1
		moveq	#-1,d4
		bsr	.win
		move.w	Fighter2+f_wins,d3
		lea	FP+13*FROW+20,a1
		moveq	#1,d4
.win		subq.w	#1,d3
		bmi	.x
		lea	TxtWin,a0
		moveq	#14,d2
		move.l	a1,-(sp)
		bsr	Str
		move.l	(sp)+,a1
		add.w	d4,a1
		bra	.win
.x		rts
.fr		moveq	#2,d0
.f		move.l	#-1,84+4(a0,d0.w*4)
		move.l	#-1,168+4(a0,d0.w*4)
		move.l	#-1,84+20(a0,d0.w*4)
		move.l	#-1,168+20(a0,d0.w*4)
		dbf	d0,.f
		rts
TxtWin:		dc.b	"*",0

; a0 = Text, a1 = Ziel, d2 = Farbe; Schatten in Farbe 1
Str:		moveq	#0,d0
		move.b	(a0)+,d0
		beq	.x
		lea	FontMap,a3
		move.b	0(a3,d0.w),d0
		lea	Font8,a3
		lea	0(a3,d0.w*8),a3
		move.l	a1,-(sp)
		moveq	#0,d5
		moveq	#8,d0
.r		moveq	#0,d1
		tst.w	d0
		beq	.z
		move.b	(a3)+,d1
.z		move.b	d1,d6
		not.b	d6
		and.b	d5,d6			; Schatten ausserhalb des Zeichens
		btst	#0,d2
		beq	.p0
		or.b	d1,d6
.p0		move.b	d6,(a1)
		btst	#1,d2
		beq	.p1
		move.b	d1,84(a1)
.p1		btst	#2,d2
		beq	.p2
		move.b	d1,168(a1)
.p2		btst	#3,d2
		beq	.p3
		move.b	d1,252(a1)
.p3		move.b	d1,d5
		lsr.b	#1,d5
		lea	FROW(a1),a1
		dbf	d0,.r
		move.l	(sp)+,a1
		addq.l	#1,a1
		bra	Str
.x		rts

; Lebensbalken 96 Pixel: a5 = Kaempfer, a0 = Ziel, d7 = 0 leert nach rechts / 1 nach links
Bar:		move.l	f_hp(a5),d0		; hp und hpshow zusammen
		cmp.l	f_drawn(a5),d0
		beq	.x
		move.l	d0,f_drawn(a5)
		moveq	#2,d6			; drei Langworte
.lw		moveq	#2,d2
		sub.w	d6,d2
		lsl.w	#5,d2			; linker Rand des Langworts
		move.w	f_hp(a5),d0
		bsr	.mask
		move.l	d0,d3			; H = Leben
		move.w	f_hpshow(a5),d0
		bsr	.mask
		move.l	d0,d5
		not.l	d5			; E = leer
		move.l	d3,d4
		not.l	d4
		and.l	d0,d4			; T = eben verloren
		lea	(a0),a1
		lea	.col(pc),a2
		moveq	#5,d2
.r		move.b	(a2)+,d1
		move.l	d5,d0
		lsr.b	#1,d1
		bcc	.a
		or.l	d3,d0
.a		move.l	d0,(a1)
		move.l	d4,d0
		lsr.b	#1,d1
		bcc	.b
		or.l	d3,d0
.b		move.l	d0,84(a1)
		move.l	d4,d0
		or.l	d5,d0
		lsr.b	#1,d1
		bcc	.c
		or.l	d3,d0
.c		move.l	d0,168(a1)
		move.l	d4,252(a1)
		lea	FROW(a1),a1
		dbf	d2,.r
		addq.l	#4,a0
		dbf	d6,.lw
.x		rts
.col		dc.b	2,2,3,3,4,4
.mask		tst.w	d7			; d0 = Breite, d2 = Rand -> d0 = 32 Bit
		bne	.lm
		neg.w	d0			; rechtsbuendig = Komplement der linken Luecke
		add.w	#96,d0
		bsr	.lm
		not.l	d0
		rts
.lm		sub.w	d2,d0
		bgt	.m1
		moveq	#0,d0
		rts
.m1		cmp.w	#32,d0
		blt	.m2
		moveq	#-1,d0
		rts
.m2		moveq	#-1,d1
		lsr.l	d0,d1
		not.l	d1
		move.l	d1,d0
		rts
LineTrash:	ds.b	32
FrontF:		dc.l	0
CamF:		dc.w	0
