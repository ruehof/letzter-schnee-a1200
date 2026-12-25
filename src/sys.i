; ===========================================================================
;  Vertical-Blank-Interrupt: Musik, Effekte, Tastatur, Zaehler
; ===========================================================================
Vbi:		movem.l	d0-d7/a0-a6,-(sp)
		lea	$dff000,a6
		btst	#5,$1f(a6)
		beq	.end
		move.w	#$0030,$9c(a6)		; VBI quittieren, Copper-Merker zuruecksetzen
		move.w	#$0030,$9c(a6)
		addq.w	#1,VbiCnt
		bsr	Keyboard
		tst.w	MusicOn
		beq	.end
		bsr	Music
.end		movem.l	(sp)+,d0-d7/a0-a6
		rte

Keyboard:	tst.b	KeyAck
		beq	.n
		clr.b	KeyAck
		and.b	#$bf,$bfee01		; Handshake beenden
.n		btst	#3,$bfed01
		beq	.no
		moveq	#0,d0
		move.b	$bfec01,d0
		or.b	#$40,$bfee01
		move.b	#1,KeyAck
		not.b	d0
		ror.b	#1,d0
		lea	Keys,a0
		moveq	#0,d1
		move.b	d0,d1
		and.w	#$7f,d1
		tst.b	d0
		smi	d2			; losgelassen?
		not.b	d2
		move.b	d2,0(a0,d1.w)
		beq	.no
		move.b	d1,LastKey
.no		rts

; ---------------------------------------------------------------------------
;  Musik + Effekte.  Kanal 0 Schlagzeug, 1 Bass, 2 Glocken, 3 Streicher/Effekt
;  Ablauf ohne Warteschleifen: Tick n-1 DMA aus, Tick 0 neue Werte, Tick 1 Loop
; ---------------------------------------------------------------------------
MUSSPEED	equ	7			; 7 Ticks je Sechzehntel = 107 Schlaege je Minute
Music:		lea	Chans,a4
		move.w	MusTick,d0
		addq.w	#1,d0
		cmp.w	#MUSSPEED,d0
		blt	.t
		moveq	#0,d0
.t		move.w	d0,MusTick
		cmp.w	#MUSSPEED-1,d0
		beq	.pre
		tst.w	d0
		beq	.row
		cmp.w	#1,d0
		beq	.loops
		bra	.sfx
.row		move.l	MusPos,a0		; vorbereitete Zeile starten
		lea	$a0(a6),a1
		moveq	#0,d5
		moveq	#3,d7
.ch		move.b	(a0),d0
		beq	.next
		cmp.w	#0,d7
		bne	.free
		tst.w	SfxTime			; Kanal 3 gerade vom Effekt belegt
		bne	.next
.free		cmp.b	#255,d0
		bne	.play
		move.w	#0,8(a1)
		bra	.next
.play		and.w	#$ff,d0
		subq.w	#1,d0
		lsl.w	#3,d0
		lea	smp_tab,a2
		add.w	d0,a2
		move.l	(a2)+,d1
		move.l	d1,(a1)
		move.w	(a2)+,4(a1)
		moveq	#0,d2
		move.b	1(a0),d2
		move.w	d2,8(a1)
		move.w	2(a0),6(a1)
		move.w	(a2),d3
		bne	.lp
		move.l	#NULLSMP,d1
		moveq	#1,d3
		bra	.lp2
.lp		moveq	#0,d2			; Schleife = letzte d3 Worte des Klangs
		move.w	-2(a2),d2
		sub.w	d3,d2
		add.l	d2,d1
		add.l	d2,d1
.lp2		move.l	d1,(a4)
		move.w	d3,4(a4)
		moveq	#3,d4
		sub.w	d7,d4
		bset	d4,d5
.next		addq.l	#4,a0
		lea	16(a1),a1
		addq.l	#6,a4
		dbf	d7,.ch
		cmp.l	#Song+SONGLEN,a0
		blt	.pos
		lea	Song+SONGLOOP,a0
.pos		move.l	a0,MusPos
		move.w	d5,MusTrig
		or.w	#$8000,d5
		move.w	d5,$96(a6)
		bra	.sfx
.loops		move.w	MusTrig,d5
		lea	$a0(a6),a1
		moveq	#0,d4
.l1		btst	d4,d5
		beq	.l2
		move.l	(a4),(a1)
		move.w	4(a4),4(a1)
.l2		addq.l	#6,a4
		lea	16(a1),a1
		addq.w	#1,d4
		cmp.w	#4,d4
		blt	.l1
		bra	.sfx
.pre		move.l	MusPos,a0		; DMA der gleich neu angeschlagenen Kanaele aus
		moveq	#0,d5
		moveq	#0,d4
.p1		move.b	(a0),d0
		beq	.p2
		cmp.b	#255,d0
		beq	.p2
		cmp.w	#3,d4
		bne	.p3
		tst.w	SfxTime
		bne	.p2
.p3		bset	d4,d5
.p2		addq.l	#4,a0
		addq.w	#1,d4
		cmp.w	#4,d4
		blt	.p1
		move.w	d5,$96(a6)
.sfx		; --- Effektkanal
		tst.w	SfxTime
		beq	.idle
		subq.w	#1,SfxTime
.idle		move.w	SfxPhase,d0
		beq	.new
		subq.w	#1,d0
		bne	.ph2
		move.l	SfxPtr,a0		; Phase 1: starten
		move.l	(a0)+,$d0(a6)
		move.w	(a0),$d4(a6)
		move.w	SfxPer,$d6(a6)
		move.w	SfxVol,$d8(a6)
		move.w	#$8008,$96(a6)
		move.w	#2,SfxPhase
		rts
.ph2		move.l	#NULLSMP,$d0(a6)	; Phase 2: Schleife stumm
		move.w	#1,$d4(a6)
		clr.w	SfxPhase
		rts
.new		move.w	SfxReq,d0
		beq	.none
		clr.w	SfxReq
		clr.w	SfxPrioN
		subq.w	#1,d0
		lsl.w	#4,d0
		lea	SfxTab,a0
		add.w	d0,a0
		move.w	(a0)+,d1		; Sample
		move.w	(a0)+,SfxPer
		move.w	(a0)+,SfxVol
		move.w	(a0)+,SfxTime
		subq.w	#1,d1
		lsl.w	#3,d1
		lea	smp_tab,a0
		add.w	d1,a0
		move.l	a0,SfxPtr
		move.w	#8,$96(a6)
		move.w	#1,SfxPhase
.none		rts

; d0 = Effektnummer (hoehere Nummer = hoehere Prioritaet)
Sfx:		cmp.w	SfxPrioN,d0
		blt	.no
		move.w	d0,SfxPrioN
		move.w	d0,SfxReq
.no		rts
SX_MENU		equ	1
SX_SWISH	equ	2
SX_JUMP		equ	3
SX_BLOCK	equ	4
SX_CUT		equ	5
SX_WAVE		equ	6
SX_HEAVY	equ	7
SX_HURT		equ	8
SX_KIAI		equ	9
SX_RIN		equ	10
SX_GONG		equ	11
SfxTab:		dc.w	SM_KA,212,50,4,0,0,0,0		; Sample, Periode, Lautstaerke, Dauer
		dc.w	SM_SWISH,190,54,7,0,0,0,0
		dc.w	SM_SWISH,330,34,10,0,0,0,0
		dc.w	SM_CLANG,212,60,18,0,0,0,0
		dc.w	SM_CUT,212,64,11,0,0,0,0
		dc.w	SM_WAVE,212,60,21,0,0,0,0
		dc.w	SM_HEAVY,220,64,18,0,0,0,0
		dc.w	SM_HURT,424,64,13,0,0,0,0
		dc.w	SM_KIAI,424,64,17,0,0,0,0
		dc.w	SM_RIN,212,60,27,0,0,0,0
		dc.w	SM_GONG,212,64,42,0,0,0,0

; ===========================================================================
;  Eingabe
; ===========================================================================
ReadInput:	move.w	$c(a6),d0		; Joystick Port 2
		bsr	JoyDir
		btst	#7,$bfe001
		bne	.nf
		bset	#B_A,d1
.nf		move.w	$16(a6),d2
		btst	#14,d2
		bne	.nb
		bset	#B_B,d1
.nb		lea	Keys,a0
		lea	KeyMap0,a1
		bsr	KeyBits
		move.w	d1,JoyA
		moveq	#0,d1
		cmp.w	#1,Ctl1Used		; Port 1 nur im Zweispielermodus (sonst Maus!)
		bne	.nop1
		move.w	$a(a6),d0
		bsr	JoyDir
		btst	#6,$bfe001
		bne	.nf2
		bset	#B_A,d1
.nf2		btst	#10,d2
		bne	.nop1
		bset	#B_B,d1
.nop1		lea	KeyMap1,a1
		bsr	KeyBits
		move.w	d1,JoyB
		move.w	#$ff00,$34(a6)
		rts
JoyDir:		moveq	#0,d1
		btst	#1,d0
		beq	.nr
		bset	#B_RIGHT,d1
.nr		btst	#9,d0
		beq	.nl
		bset	#B_LEFT,d1
.nl		move.w	d0,d3
		add.w	d3,d3
		eor.w	d0,d3
		btst	#1,d3
		beq	.nd
		bset	#B_DOWN,d1
.nd		btst	#9,d3
		beq	.nu
		bset	#B_UP,d1
.nu		rts
KeyBits:	moveq	#0,d3
.k		moveq	#0,d0
		move.b	(a1)+,d0
		bmi	.e
		tst.b	0(a0,d0.w)
		beq	.n
		bset	d3,d1
.n		addq.w	#1,d3
		bra	.k
.e		rts
KeyMap0:	dc.b	$11,$21,$20,$22,$23,$24,-1	; W S A D  F G
KeyMap1:	dc.b	$4c,$4d,$4f,$4e,$27,$28,-1	; Cursor   K L
		even

Rnd:		move.l	Seed,d0			; -> d0.w Zufall
		move.l	d0,d1
		lsl.l	#5,d0
		eor.l	d0,d1
		move.l	d1,d0
		swap	d0
		lsr.w	#1,d0
		eor.w	d0,d1
		move.l	d1,d0
		lsl.l	#7,d0
		add.l	#$3c6ef35f,d0
		eor.l	d1,d0
		move.l	d0,Seed
		swap	d0
		rts

