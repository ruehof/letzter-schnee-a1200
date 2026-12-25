; ===========================================================================
;  Spiellogik.  a5 = Kaempfer, a4 = Gegner
; ===========================================================================
FX		equ	65536
GRAV		equ	FX*26/100
JUMPV		equ	FX*56/10

; --- Animationen: Bild,Dauer ... $fe,Ereignis  $ff,0 Schleife / 1 halten / 2 Ende
EV_BALL		equ	1
EV_HOP		equ	2
EV_SWISH	equ	3
EV_REHIT	equ	4
EV_SPINEND	equ	5
A_Idle:		dc.b	FR_IDLE0,11,FR_IDLE1,9,FR_IDLE2,12,FR_IDLE1,9,$ff,0
A_WalkF:	dc.b	FR_WALK0,5,FR_WALK1,5,FR_WALK2,5,FR_WALK3,5,FR_WALK4,5,FR_WALK5,5,$ff,0
A_WalkB:	dc.b	FR_WALK0,6,FR_WALK5,6,FR_WALK4,6,FR_WALK3,6,FR_WALK2,6,FR_WALK1,6,$ff,0
A_Crouch:	dc.b	FR_CROUCH,1,$ff,1
A_Jump:		dc.b	FR_CROUCH,2,FR_RISE,11,FR_TUCK,19,FR_RISE,1,$ff,1
A_Cut:		dc.b	FR_CUT0,3,$fe,EV_SWISH,FR_CUT1,4,FR_CUT2,7,FR_CUT0,3,$ff,2
A_Heavy:	dc.b	FR_HEAVY0,7,$fe,EV_SWISH,FR_HEAVY1,5,FR_HEAVY2,11,FR_CUT0,3,$ff,2
A_Low:		dc.b	FR_LOW0,5,$fe,EV_SWISH,FR_LOW1,5,FR_LOW2,9,$ff,2
A_Stab:		dc.b	FR_CROUCH,2,$fe,EV_SWISH,FR_STAB,7,FR_CROUCH,5,$ff,2
A_Upper:	dc.b	FR_UP0,4,$fe,EV_SWISH,$fe,EV_HOP,FR_UP1,9,FR_RISE,30,$ff,1
A_AirCut:	dc.b	FR_TUCK,2,$fe,EV_SWISH,FR_AIR1,7,FR_TUCK,40,$ff,1
A_Wave:		dc.b	FR_WAVE0,13,$fe,EV_BALL,FR_WAVE1,6,FR_CUT2,13,$ff,2
A_Spin:		dc.b	FR_CUT0,3
		rept	3
		dc.b	$fe,EV_SWISH,$fe,EV_REHIT,FR_SPIN0,4,FR_SPIN1,3,FR_SPIN2,4
		endr
		dc.b	$fe,EV_SPINEND,FR_TUCK,30,$ff,1
A_HitHi:	dc.b	FR_HIT0,40,$ff,1
A_HitLo:	dc.b	FR_HIT1,40,$ff,1
A_Block:	dc.b	FR_BLOCK,40,$ff,1
A_CBlock:	dc.b	FR_CBLOCK,40,$ff,1
A_Knock:	dc.b	FR_FALL0,14,FR_FALL1,60,$ff,1
A_Lie:		dc.b	FR_LIE,40,$ff,1
A_GetUp:	dc.b	FR_GETUP,9,FR_CROUCH,6,$ff,2
A_Win:		dc.b	FR_WIN0,46,FR_WIN1,90,$ff,1
		even

; --- Angriffe je cmd
C_PUNCH		equ	1
C_KICK		equ	2
C_SWEEP		equ	3
C_CPUNCH	equ	4
C_UPPER		equ	5
C_BALL		equ	6
C_SPIN		equ	7
CmdTab:		dc.l	A_Cut,A_Heavy,A_Low,A_Stab,A_Upper,A_Wave,A_Spin

; --- Trefferzonen: Bild, x1,x2,y1,y2, Schaden, Flags
HF_LOW		equ	1			; nur geduckt zu blocken
HF_HIGH		equ	2			; nur stehend zu blocken
HF_KNOCK	equ	4			; wirft um
HF_HEAVY	equ	8
HitTab:		dc.b	FR_CUT1,8,78,44,92,7,0,0
		dc.b	FR_HEAVY1,8,90,26,96,12,HF_HEAVY,0
		dc.b	FR_STAB,8,82,28,56,6,0,0
		dc.b	FR_LOW1,4,76,0,24,9,HF_LOW|HF_KNOCK,0
		dc.b	FR_UP1,0,60,44,126,15,HF_KNOCK|HF_HEAVY,0
		dc.b	FR_AIR1,-6,68,-6,64,10,HF_HIGH|HF_HEAVY,0
		dc.b	FR_SPIN0,-66,56,36,76,7,HF_HEAVY,0
		dc.b	FR_SPIN2,-56,76,36,76,7,HF_HEAVY,0
		dc.b	-1
		even

GameLogic:	tst.w	Mode
		bne	FightLogic
; ---------------------------------------------------------------- Titelbild
TitleLogic:	addq.w	#1,IdleT
		move.w	JoyA,d0
		or.w	JoyB,d0
		move.w	JoyOld,d1
		move.w	d0,JoyOld
		not.w	d1
		and.w	d0,d1			; neu gedrueckt
		beq	.nu
		btst	#B_DOWN,d1
		beq	.nd
		addq.w	#1,Menu
		cmp.w	#3,Menu
		bne	.mv
		clr.w	Menu
		bra	.mv
.nd		btst	#B_UP,d1
		beq	.nu
		subq.w	#1,Menu
		bpl	.mv
		move.w	#2,Menu
.mv		move.w	#1,MenuDirty
		clr.w	IdleT
		moveq	#SX_MENU,d0
		bsr	Sfx
.nu		btst	#B_A,d1
		bne	StartMatch
		cmp.w	#1500,IdleT		; nach 30 s Vorfuehrkampf
		blt	.x
		moveq	#2,d2
		moveq	#2,d3
		bra	StartM2
.x		rts

StartMatch:	move.w	Menu,d0
		lsl.w	#2,d0
		lea	.ct(pc,d0.w),a0
		move.w	(a0)+,d2
		move.w	(a0),d3
		bra	StartM2
.ct		dc.w	0,2,0,1,2,2
StartM2:	move.w	d2,Fighter1+f_ctl
		move.w	d3,Fighter2+f_ctl
		clr.w	Attract
		cmp.w	#2,d2
		bne	.na
		move.w	#1,Attract
.na		cmp.w	#1,d3
		seq	d0
		and.w	#1,d0
		move.w	d0,Ctl1Used
		clr.w	Opp			; Leiter beginnt beim ersten Gegner
		cmp.w	#2,d2
		beq	.cyc
		cmp.w	#2,d3
		beq	NextMatch
.cyc		move.w	StageV,Opp		; Zweispieler/Vorfuehrung: Buehnen wechseln durch
		addq.w	#1,StageV
		cmp.w	#3,StageV
		bne	NextMatch
		clr.w	StageV
NextMatch:	clr.w	Fighter1+f_wins
		clr.w	Fighter2+f_wins
		clr.w	Round
		clr.b	LastKey
		move.w	#2,Request		; Hauptschleife laedt die Buehne
		rts

NewRound:	lea	Fighter1,a5
		move.w	#192,f_x(a5)
		move.w	#0,f_face(a5)
		bsr	ResetF
		lea	Fighter2,a5
		move.w	#352,f_x(a5)
		move.w	#1,f_face(a5)
		bsr	ResetF
		move.w	#128,CamX
		clr.w	Phase
		move.w	#95,PTime
		clr.w	Proj+p_on
		clr.w	Proj+p_SIZE+p_on
		clr.w	HitStop
		clr.w	Slow
		clr.w	Shake
		clr.w	KoFx
		move.w	#60,TimeSec
		move.w	#50,TimeSub
		move.w	#-1,TimeShown
		move.w	#1,HudDirty
		move.w	Round,d0
		addq.w	#1,d0
		cmp.w	#3,d0
		ble	.t
		moveq	#3,d0
.t		move.w	d0,TextId
		moveq	#SX_GONG,d0
		bra	Sfx

ResetF:		clr.l	f_h(a5)
		clr.l	f_vx(a5)
		clr.l	f_vy(a5)
		clr.l	f_push(a5)
		move.w	#HPMAX,f_hp(a5)
		move.w	#HPMAX,f_hpshow(a5)
		clr.w	f_stun(a5)
		clr.w	f_flash(a5)
		clr.w	f_qcf(a5)
		clr.w	f_cmd(a5)
		clr.w	f_combo(a5)
		move.w	#25,f_aitime(a5)	; kurze Schonfrist zum Rundenbeginn
		clr.w	f_aiin(a5)
GoIdle:		move.w	#S_IDLE,f_state(a5)
		clr.l	f_vx(a5)
		lea	A_Idle,a0
; a0 = Animation neu starten
StartAnim:	move.l	a0,f_astart(a5)
		move.l	a0,f_anim(a5)
		clr.w	f_atime(a5)
		bra	AnimTick
SetAnim:	cmp.l	f_astart(a5),a0
		bne	StartAnim
		rts

GoTitle:	move.w	#1,Request
		rts

; ---------------------------------------------------------------- Kampf
FightLogic:	tst.w	Attract			; Vorfuehrung: Feuer beendet sie
		beq	.noatt
		move.w	JoyA,d0
		move.w	JoyOld,d1
		move.w	d0,JoyOld
		not.w	d1
		and.w	d1,d0
		btst	#B_A,d0
		bne	GoTitle
.noatt		cmp.b	#$45,LastKey		; ESC -> Titel
		bne	.noesc
		clr.b	LastKey
		bra	GoTitle
.noesc		bsr	BurstMove
		tst.w	HitStop
		beq	.run
		subq.w	#1,HitStop
		rts
.run		move.w	Phase,d0
		add.w	d0,d0
		move.w	.pt(pc,d0.w),d0
		jmp	.pt(pc,d0.w)
.pt		dc.w	PhIntro-.pt,PhFight-.pt,PhKo-.pt,PhWin-.pt

PhIntro:	bsr	AnimBoth
		subq.w	#1,PTime
		bne	.x
		cmp.w	#4,TextId		; erst "Runde n", dann "Hajime!"
		beq	.go
		move.w	#4,TextId
		move.w	#38,PTime
		moveq	#SX_KIAI,d0
		bra	Sfx
.go		clr.w	TextId
		move.w	#1,Phase
		clr.w	PerfMax			; Messwerte ab Kampfbeginn
		clr.w	PerfDrops
		clr.l	PerfSum
		clr.l	PerfCnt
.x		rts

PhFight:	subq.w	#1,TimeSub
		bne	.nt
		move.w	#50,TimeSub
		subq.w	#1,TimeSec
		bne	.nt
		move.w	#6,TextId		; ZEIT UM
		clr.w	Proj+p_on
		clr.w	Proj+p_SIZE+p_on
		moveq	#SX_GONG,d0
		bsr	Sfx
		move.w	#2,Phase
		move.w	#100,PTime
		lea	Fighter1,a5
		lea	Fighter2,a4
		bsr	Neutral
		exg	a4,a5
		bsr	Neutral
.nt		bsr	Simulate
		cmp.w	#1,Phase
		bne	.x
		tst.w	Fighter1+f_hp
		ble	.ko
		tst.w	Fighter2+f_hp
		bgt	.x
.ko		move.w	#5,TextId		; der letzte Schnitt: Welt in Rot
		move.w	#2,Phase
		move.w	#150,PTime
		move.w	#1,Slow
		move.w	#1,KoFx
		clr.w	Proj+p_on
		clr.w	Proj+p_SIZE+p_on
		moveq	#SX_GONG,d0
		bsr	Sfx
.x		rts

Neutral:	cmp.w	#S_CROUCH,f_state(a5)
		bgt	.x
		bsr	GoIdle
.x		rts

PhKo:		subq.w	#1,PTime
		beq	.end
		cmp.w	#64,PTime		; Zeitlupe und Rot nur am Anfang
		bge	.s
		clr.w	Slow
		clr.w	KoFx
.s		tst.w	Slow
		beq	.sim
		move.w	Frame,d0
		and.w	#3,d0
		bne	.w0
.sim		bra	Simulate
.w0		rts
.end		move.w	#3,Phase
		move.w	#190,PTime
		move.w	Fighter1+f_hp,d0
		move.w	Fighter2+f_hp,d1
		lea	Fighter1,a5
		moveq	#7,d2
		cmp.w	d1,d0
		bgt	.w
		beq	.draw
		lea	Fighter2,a5
		tst.w	Fighter1+f_ctl		; Mensch gegen Rechner verloren?
		bne	.w
		cmp.w	#2,f_ctl(a5)
		bne	.w
		moveq	#8,d2
.w		addq.w	#1,f_wins(a5)
		move.w	#1,HudDirty
		move.w	d2,TextId
		clr.l	f_vx(a5)
		clr.l	f_h(a5)
		move.w	#S_WIN,f_state(a5)
		lea	A_Win,a0
		bsr	StartAnim
		moveq	#SX_RIN,d0
		bra	Sfx
.draw		move.w	#9,TextId
		rts

PhWin:		bsr	AnimBoth
		subq.w	#1,PTime
		bne	.x
		cmp.w	#10,TextId
		beq	GoTitle
		addq.w	#1,Round
		cmp.w	#2,Fighter1+f_wins
		beq	.p1
		cmp.w	#2,Fighter2+f_wins
		beq	GoTitle
		cmp.w	#5,Round
		beq	GoTitle
		bra	NewRound
.p1		tst.w	Fighter1+f_ctl
		bne	GoTitle
		cmp.w	#2,Fighter2+f_ctl
		bne	GoTitle
		addq.w	#1,Opp			; naechster Gegner, naechste Buehne
		cmp.w	#3,Opp
		bne	NextMatch
		subq.w	#1,Opp
		move.w	#10,TextId		; Abspann
		move.w	#350,PTime
.x		rts

AnimBoth:	lea	Fighter1,a5
		bsr	AnimTick
		lea	Fighter2,a5
		bra	AnimTick

Simulate:	lea	Fighter1,a5
		lea	Fighter2,a4
		bsr	FInput
		exg	a4,a5
		bsr	FInput
		lea	Fighter1,a5
		lea	Fighter2,a4
		bsr	FUpdate
		exg	a4,a5
		bsr	FUpdate
		bsr	PushApart
		lea	Fighter1,a5
		lea	Fighter2,a4
		bsr	FAttack
		exg	a4,a5
		bsr	FAttack
		bsr	ProjMove
Camera:	tst.w	TextId			; Text steht im Bild: Kamera ruht
		bne	.x
		move.w	Fighter1+f_x,d0
		add.w	Fighter2+f_x,d0
		lsr.w	#1,d0
		sub.w	#VISW/2,d0
		bpl	.a
		moveq	#0,d0
.a		cmp.w	#CAMMAX,d0
		ble	.b
		move.w	#CAMMAX,d0
.b		move.w	CamX,d1			; weich nachziehen, max. 4 Pixel
		sub.w	d1,d0
		beq	.x
		move.w	d0,d2
		asr.w	#2,d2
		bne	.c
		moveq	#1,d2
		tst.w	d0
		bpl	.c
		moveq	#-1,d2
.c		cmp.w	#4,d2
		ble	.d
		moveq	#4,d2
.d		cmp.w	#-4,d2
		bge	.e
		moveq	#-4,d2
.e		add.w	d2,d1
		move.w	d1,CamX
.x		rts

; ---------------------------------------------------------------- Eingabe -> Befehl
FInput:		move.w	f_in(a5),f_old(a5)
		clr.w	f_cmd(a5)
		tst.w	f_qcf(a5)
		beq	.q1
		subq.w	#1,f_qcf(a5)
.q1		cmp.w	#1,Phase
		beq	.act
		clr.w	f_in(a5)
		rts
.act		move.w	f_ctl(a5),d0
		cmp.w	#2,d0
		beq	AiInput
		move.w	JoyA,d1
		tst.w	d0
		beq	.j
		move.w	JoyB,d1
.j		move.w	d1,f_in(a5)
		btst	#B_DOWN,d1
		beq	.nd
		move.w	#14,f_qcf(a5)
.nd		move.w	f_old(a5),d2
		not.w	d2
		and.w	d1,d2			; frisch gedrueckt
		bsr	FwdBits			; d3 = Bit vorwaerts, d4 = Bit zurueck
		btst	#B_A,d2
		bne	.fire
		btst	#B_B,d2
		bne	.kick
		rts
.fire		moveq	#C_SPIN,d0
		btst	#B_DOWN,d1
		bne	.low
		tst.w	f_qcf(a5)		; unten -> vorn/hinten + Feuer = Spezialangriff
		beq	.nq
		btst	d4,d1
		bne	.set
		moveq	#C_BALL,d0
		btst	d3,d1
		bne	.set
.nq		moveq	#C_UPPER,d0
		btst	#B_UP,d1
		bne	.set
		moveq	#C_KICK,d0
		btst	d3,d1
		bne	.set
		moveq	#C_SPIN,d0
		btst	d4,d1
		bne	.set
		moveq	#C_PUNCH,d0
		bra	.set
.low		moveq	#C_BALL,d0		; unten+vorn+Feuer geht auch direkt
		btst	d3,d1
		bne	.set
		moveq	#C_CPUNCH,d0
		btst	d4,d1
		bne	.set
		moveq	#C_SWEEP,d0
		bra	.set
.kick		moveq	#C_SWEEP,d0
		btst	#B_DOWN,d1
		bne	.set
		moveq	#C_KICK,d0
.set		move.w	d0,f_cmd(a5)
		rts

FwdBits:	moveq	#B_RIGHT,d3
		moveq	#B_LEFT,d4
		tst.w	f_face(a5)
		beq	.r
		exg	d3,d4
.r		rts

; ---------------------------------------------------------------- Computergegner
AiInput:	subq.w	#1,f_aitime(a5)
		bgt	.keep
		bsr	FwdBits
		moveq	#0,d5			; neue Eingabe
		moveq	#8,d6			; Dauer
		move.w	f_x(a4),d7
		sub.w	f_x(a5),d7
		bpl	.p
		neg.w	d7			; Abstand
.p		bsr	Rnd
		and.w	#255,d0
		move.w	d0,d2
		cmp.w	#S_JUMP,f_state(a5)
		beq	.air
		; Geschoss des Gegners unterwegs?
		lea	Proj,a0
		tst.w	f_char(a4)
		beq	.pp
		lea	Proj+p_SIZE,a0
.pp		tst.w	p_on(a0)
		beq	.nopr
		move.w	p_x(a0),d1
		sub.w	f_x(a5),d1
		bpl	.p3
		neg.w	d1
.p3		cmp.w	#90,d1
		bgt	.nopr
		cmp.w	#110,d2
		blt	.jumpf
		cmp.w	#215,d2
		blt	.guard
.nopr		cmp.w	#S_ATK,f_state(a4)	; Gegner schlaegt zu -> evtl. decken
		blt	.noatk
		cmp.w	#S_SPIN,f_state(a4)
		bgt	.noatk
		cmp.w	#112,d7
		bgt	.noatk
		cmp.w	#120,d2
		blt	.guard
.noatk		cmp.w	#150,d7
		bgt	.far
		cmp.w	#84,d7
		bgt	.mid
		cmp.w	#55,d2			; nah
		blt	.punch
		cmp.w	#100,d2
		blt	.kick
		cmp.w	#135,d2
		blt	.sweep
		cmp.w	#155,d2
		blt	.upper
		cmp.w	#175,d2
		blt	.cpunch
		cmp.w	#210,d2
		blt	.back
		bra	.guard
.mid		cmp.w	#95,d2
		blt	.walk
		cmp.w	#135,d2
		blt	.jumpf
		cmp.w	#165,d2
		blt	.spin
		cmp.w	#185,d2
		blt	.ball
		cmp.w	#210,d2
		blt	.kick
		cmp.w	#235,d2
		blt	.back
		moveq	#12,d6
		bra	.set
.far		cmp.w	#80,d2
		blt	.ball
		cmp.w	#115,d2
		blt	.jumpf
		moveq	#16,d6
.walk		bset	d3,d5
		addq.w	#8,d6
		bra	.set
.back		bset	d4,d5
		moveq	#14,d6
		bra	.set
.jumpf		bset	d3,d5
		bset	#B_UP,d5
		moveq	#6,d6
		bra	.set
.punch		moveq	#C_PUNCH,d0
		bra	.cmd
.kick		moveq	#C_KICK,d0
		bra	.cmd
.sweep		moveq	#C_SWEEP,d0
		bra	.cmd
.upper		moveq	#C_UPPER,d0
		bra	.cmd
.cpunch		moveq	#C_CPUNCH,d0
		bra	.cmd
.spin		moveq	#C_SPIN,d0
		bra	.cmd
.ball		moveq	#C_BALL,d0
.cmd		move.w	d0,f_cmd(a5)
		moveq	#14,d6
		bra	.set
.guard		bset	d4,d5
		btst	#0,d2
		beq	.g1
		bset	#B_DOWN,d5
.g1		moveq	#16,d6
		bra	.set
.air		moveq	#3,d6
		cmp.w	#84,d7
		bgt	.set
		cmp.w	#90,d2
		bgt	.set
		move.w	#C_KICK,f_cmd(a5)
.set		move.w	d5,f_aiin(a5)
		cmp.w	#2,f_ctl(a4)		; gegen Menschen: Reaktionszeit je Runde kuerzer
		beq	.hard
		move.w	Round,d0		; spaetere Gegner reagieren schneller
		add.w	Opp,d0
		cmp.w	#3,d0
		ble	.lv
		moveq	#3,d0
.lv		mulu	#6,d0
		add.w	#20,d6
		sub.w	d0,d6
.hard		move.w	d6,f_aitime(a5)
.keep		move.w	f_aiin(a5),f_in(a5)
		rts

; ---------------------------------------------------------------- Zustandsmaschine
FUpdate:	tst.w	f_flash(a5)
		beq	.nf
		subq.w	#1,f_flash(a5)
.nf		move.w	f_hpshow(a5),d0		; weisser Schadensbalken laeuft nach
		cmp.w	f_hp(a5),d0
		ble	.hs
		tst.w	f_stun(a5)
		bne	.hs
		subq.w	#1,f_hpshow(a5)
.hs		move.w	f_state(a5),d0
		add.w	d0,d0
		lea	StateTab,a0
		move.w	0(a0,d0.w),d0
		jsr	0(a0,d0.w)
		; --- Bewegung
		move.l	f_x(a5),d0
		add.l	f_vx(a5),d0
		move.l	f_push(a5),d1
		beq	.np
		add.l	d1,d0
		move.l	d1,d2
		asr.l	#3,d2
		sub.l	d2,d1
		cmp.l	#$1000,d1
		bgt	.pk
		cmp.l	#-$1000,d1
		blt	.pk
		moveq	#0,d1
.pk		move.l	d1,f_push(a5)
.np		move.w	CamX,d1			; am Bildrand festhalten
		add.w	#36,d1
		swap	d0
		cmp.w	d1,d0
		bge	.l
		move.w	d1,d0
.l		add.w	#VISW-72,d1
		cmp.w	d1,d0
		ble	.r
		move.w	d1,d0
.r		swap	d0
		move.l	d0,f_x(a5)
		move.l	f_h(a5),d0
		bne	.air
		tst.l	f_vy(a5)
		ble	.gnd
.air		add.l	f_vy(a5),d0
		sub.l	#GRAV,f_vy(a5)
		tst.l	d0
		bgt	.fly
		moveq	#0,d0
		move.l	d0,f_h(a5)
		move.l	d0,f_vy(a5)
		bsr	Landed
		bra	.gnd
.fly		move.l	d0,f_h(a5)
.gnd		bra	AnimTick
StateTab:	dc.w	StGround-StateTab,StGround-StateTab,StGround-StateTab,StAir-StateTab,StAtk-StateTab,StAir2-StateTab,StStun-StateTab,StStun-StateTab,StSpin-StateTab
		dc.w	StNone-StateTab,StLie-StateTab,StAtk-StateTab,StNone-StateTab,StNone-StateTab

StNone:
StAtk:
StAir2:		rts

StSpin:		cmp.w	#FR_CUT0,f_frame(a5)
		beq	.x
		cmp.w	#FR_TUCK,f_frame(a5)
		beq	.x
		move.l	#10*FX,f_h(a5)		; Wirbelkick schwebt
		clr.l	f_vy(a5)
		move.l	#GRAV,f_vy(a5)
		move.l	#FX*24/10,d0
		tst.w	f_face(a5)
		beq	.r
		neg.l	d0
.r		move.l	d0,f_vx(a5)
.x		rts

StLie:		clr.l	f_vx(a5)
		subq.w	#1,f_stun(a5)
		bgt	.x
		tst.w	f_hp(a5)
		ble	.dead
		move.w	#S_GETUP,f_state(a5)
		lea	A_GetUp,a0
		bra	StartAnim
.dead		move.w	#S_DEAD,f_state(a5)
.x		rts

StStun:		subq.w	#1,f_stun(a5)
		bgt	.x
		clr.w	f_combo(a5)
		bra	GoIdle
.x		rts

StAir:		tst.w	f_cmd(a5)		; Sprungtritt
		beq	.x
		clr.w	f_hit(a5)
		move.w	#S_AIRATK,f_state(a5)
		lea	A_AirCut,a0
		bsr	StartAnim
		bra	SetFront
.x		rts

StGround:	move.w	f_x(a4),d0		; immer zum Gegner drehen
		sub.w	f_x(a5),d0
		smi	d0
		and.w	#1,d0
		move.w	d0,f_face(a5)
		move.w	f_cmd(a5),d0
		beq	.move
		cmp.w	#C_BALL,d0		; nur ein Geschoss je Kaempfer
		bne	.go
		bsr	MyProj
		tst.w	p_on(a0)
		beq	.go
		moveq	#C_PUNCH,d0
.go		clr.w	f_hit(a5)
		clr.l	f_vx(a5)
		move.w	#S_ATK,f_state(a5)
		cmp.w	#C_SPIN,d0
		bne	.ns
		move.w	#S_SPIN,f_state(a5)
.ns		subq.w	#1,d0
		lsl.w	#2,d0
		lea	CmdTab,a0
		move.l	0(a0,d0.w),a0
		bsr	StartAnim
		bra	SetFront
.move		move.w	f_in(a5),d1
		bsr	FwdBits
		btst	#B_UP,d1
		bne	.jump
		btst	#B_DOWN,d1
		bne	.crouch
		btst	d3,d1
		bne	.fwd
		btst	d4,d1
		bne	.bwd
		clr.l	f_vx(a5)
		clr.w	f_state(a5)
		lea	A_Idle,a0
		bra	SetAnim
.fwd		move.l	#FX*22/10,d0
		lea	A_WalkF,a0
		bra	.wk
.bwd		move.l	#-FX*17/10,d0
		lea	A_WalkB,a0
.wk		move.w	#S_WALK,f_state(a5)
		tst.w	f_face(a5)
		beq	.w1
		neg.l	d0
.w1		move.l	d0,f_vx(a5)
		bra	SetAnim
.crouch		clr.l	f_vx(a5)
		move.w	#S_CROUCH,f_state(a5)
		lea	A_Crouch,a0
		bra	SetAnim
.jump		moveq	#0,d0
		btst	#B_RIGHT,d1
		beq	.j1
		move.l	#FX*28/10,d0
.j1		btst	#B_LEFT,d1
		beq	.j2
		move.l	#-FX*28/10,d0
.j2		move.l	d0,f_vx(a5)
		move.l	#JUMPV,f_vy(a5)
		move.w	#S_JUMP,f_state(a5)
		moveq	#SX_JUMP,d0
		bsr	Sfx
		lea	A_Jump,a0
		bra	StartAnim

SetFront:	move.w	f_char(a5),Front
		rts
MyProj:		lea	Proj,a0
		tst.w	f_char(a5)
		beq	.x
		lea	Proj+p_SIZE,a0
.x		rts

Landed:		cmp.w	#S_KNOCK,f_state(a5)
		beq	.fall
		cmp.w	#S_KNOCK,f_state(a5)
		bgt	.x
		clr.w	f_combo(a5)
		bra	GoIdle
.fall		move.w	#S_LIE,f_state(a5)
		clr.l	f_vx(a5)
		move.w	#34,f_stun(a5)
		move.w	#6,Shake
		moveq	#SX_HEAVY,d0
		bsr	Sfx
		lea	A_Lie,a0
		bra	StartAnim
.x		rts

AnimTick:	subq.w	#1,f_atime(a5)
		bgt	.x
		move.l	f_anim(a5),a0
.next		moveq	#0,d0
		move.b	(a0)+,d0
		cmp.b	#$fe,d0
		beq	.event
		cmp.b	#$ff,d0
		beq	.ctl
		move.w	d0,f_frame(a5)
		move.b	(a0)+,d0
		move.w	d0,f_atime(a5)
		move.l	a0,f_anim(a5)
.x		rts
.ctl		move.b	(a0)+,d0
		beq	.loop
		subq.b	#1,d0
		bne	.end
		move.w	#1,f_atime(a5)		; letztes Bild halten
		rts
.loop		move.l	f_astart(a5),a0
		bra	.next
.end		bra	GoIdle
.event		move.b	(a0)+,d0
		move.l	a0,-(sp)
		bsr	.ev
		move.l	(sp)+,a0
		bra	.next
.ev		subq.w	#1,d0
		beq	SpawnBall
		subq.w	#1,d0
		beq	.hop
		subq.w	#1,d0
		beq	.swish
		subq.w	#1,d0
		beq	.rehit
		move.l	#FX*8/10,f_vy(a5)	; Ende Wirbelkick: ausgleiten
		move.w	#S_AIRATK,f_state(a5)
		rts
.rehit		clr.w	f_hit(a5)
		rts
.swish		moveq	#SX_SWISH,d0
		bra	Sfx
.hop		move.w	#S_AIRATK,f_state(a5)
		move.l	#FX*30/10,f_vy(a5)
		move.l	#FX*12/10,d0
		tst.w	f_face(a5)
		beq	.r
		neg.l	d0
.r		move.l	d0,f_vx(a5)
		rts

SpawnBall:	bsr	MyProj
		move.w	#1,p_on(a0)
		clr.w	p_anim(a0)
		move.w	f_char(a5),p_kind(a0)
		moveq	#34,d0
		move.l	#FX*38/10,d1
		tst.w	f_face(a5)
		beq	.r
		neg.w	d0
		neg.l	d1
.r		add.w	f_x(a5),d0
		move.w	d0,p_x(a0)
		clr.w	p_x+2(a0)
		move.l	d1,p_vx(a0)
		moveq	#SX_WAVE,d0
		bra	Sfx

; ---------------------------------------------------------------- Koerper schieben sich
PushApart:	lea	Fighter1,a5
		lea	Fighter2,a4
		cmp.w	#S_LIE,f_state(a5)
		bge	.x
		cmp.w	#S_LIE,f_state(a4)
		bge	.x
		move.w	f_h(a5),d0
		sub.w	f_h(a4),d0
		bpl	.a
		neg.w	d0
.a		cmp.w	#60,d0
		bgt	.x
		move.w	f_x(a4),d0
		sub.w	f_x(a5),d0
		bmi	.neg
		cmp.w	#36,d0
		bge	.x
		subq.w	#2,f_x(a5)
		addq.w	#2,f_x(a4)
		bra	.clip
.neg		cmp.w	#-36,d0
		ble	.x
		addq.w	#2,f_x(a5)
		subq.w	#2,f_x(a4)
.clip		bsr	.cl
		exg	a4,a5
.cl		move.w	CamX,d0
		add.w	#22,d0
		cmp.w	f_x(a5),d0
		ble	.c1
		move.w	d0,f_x(a5)
.c1		add.w	#VISW-44,d0
		cmp.w	f_x(a5),d0
		bge	.x
		move.w	d0,f_x(a5)
.x		rts

; ---------------------------------------------------------------- Treffer pruefen
FAttack:	tst.w	f_hit(a5)
		bne	.x
		move.w	f_state(a5),d0
		cmp.w	#S_ATK,d0
		beq	.chk
		cmp.w	#S_AIRATK,d0
		beq	.chk
		cmp.w	#S_SPIN,d0
		bne	.x
.chk		cmp.w	#S_KNOCK,f_state(a4)
		bge	.x
		lea	HitTab,a0
		move.w	f_frame(a5),d0
.find		tst.b	(a0)
		bmi	.x
		cmp.b	(a0),d0
		beq	.got
		addq.l	#8,a0
		bra	.find
.got		move.w	f_x(a4),d0		; Abstand in Blickrichtung
		sub.w	f_x(a5),d0
		tst.w	f_face(a5)
		beq	.r
		neg.w	d0
.r		move.b	1(a0),d1
		ext.w	d1
		sub.w	#13,d1
		cmp.w	d1,d0
		blt	.x
		move.b	2(a0),d1
		ext.w	d1
		add.w	#13,d1
		cmp.w	d1,d0
		bgt	.x
		move.w	f_h(a5),d2		; Hoehenvergleich
		move.b	3(a0),d1
		ext.w	d1
		add.w	d2,d1			; Angriff unten
		move.b	4(a0),d3
		ext.w	d3
		add.w	d2,d3			; Angriff oben
		move.w	f_h(a4),d4
		cmp.w	d4,d3
		blt	.x
		bsr	FrameTop		; Koerperhoehe des Gegners aus dem Bildheader
		add.w	d4,d5
		cmp.w	d5,d1
		bgt	.x
		move.w	#1,f_hit(a5)
		; Funke zwischen den beiden
		move.w	f_x(a4),d0
		moveq	#-10,d6
		tst.w	f_face(a5)
		beq	.s1
		neg.w	d6
.s1		add.w	d6,d0
		add.w	d1,d3
		asr.w	#1,d3
		cmp.w	d5,d3
		ble	.s2
		move.w	d5,d3
.s2		moveq	#0,d1
		move.b	5(a0),d1		; Schaden
		moveq	#0,d2
		move.b	6(a0),d2		; Flags
		move.w	f_face(a5),d6
		bra	ApplyHit
.x		rts

FrameTop:	move.w	f_char(a4),d5
		add.w	d5,d5
		add.w	f_face(a4),d5
		mulu	#NFR,d5
		add.w	f_frame(a4),d5
		lsl.w	#4,d5
		lea	Frames,a1
		move.w	6(a1,d5.l),d5
		sub.w	#14,d5
		rts

; a4 = Opfer, d0/d3 = Funkenort, d1 = Schaden, d2 = Flags, d6 = Schlagrichtung
ApplyHit:	move.l	a5,-(sp)
		move.l	a4,a5
		; --- geblockt?
		move.w	f_state(a5),d4
		cmp.w	#S_BLOCK,d4
		beq	.can
		cmp.w	#S_CROUCH,d4
		bgt	.hit
.can		move.w	f_in(a5),d5
		moveq	#B_LEFT,d7		; "zurueck" = weg vom Schlag
		tst.w	d6
		bne	.d
		moveq	#B_RIGHT,d7
.d		btst	d7,d5
		beq	.hit
		btst	#B_DOWN,d5
		beq	.stand
		btst	#1,d2			; Sprungangriff geduckt nicht zu blocken
		bne	.hit
		lea	A_CBlock,a0
		bra	.blk
.stand		btst	#0,d2			; Fussfeger stehend nicht zu blocken
		bne	.hit
		lea	A_Block,a0
.blk		moveq	#1,d4
		bsr	AddSpark
		movem.l	d1/d6,-(sp)
		bsr	StartAnim
		movem.l	(sp)+,d1/d6
		move.w	#S_BLOCK,f_state(a5)
		move.w	#13,f_stun(a5)
		clr.l	f_vx(a5)
		lsr.w	#3,d1			; Blockschaden
		cmp.w	f_hp(a5),d1
		bge	.nochip
		sub.w	d1,f_hp(a5)
.nochip		move.l	#FX*28/10,d1
		bsr	.push
		move.w	#4,HitStop
		moveq	#SX_BLOCK,d0
		bsr	Sfx
		bra	.done
.hit		moveq	#0,d4
		bsr	AddSpark
		move.w	#4,f_flash(a5)
		addq.w	#1,f_combo(a5)
		sub.w	d1,f_hp(a5)
		bgt	.alive
		clr.w	f_hp(a5)
		bra	.knock
.alive		cmp.w	#4,f_combo(a5)		; keine Endloskombos
		bge	.knock
		tst.l	f_h(a5)
		bne	.knock
		btst	#2,d2
		bne	.knock
		clr.l	f_vx(a5)
		move.w	#S_HIT,f_state(a5)
		move.w	#17,f_stun(a5)
		lea	A_HitHi,a0
		cmp.w	#62,d3
		bgt	.hi
		lea	A_HitLo,a0
.hi		movem.l	d1/d2/d6,-(sp)
		bsr	StartAnim
		movem.l	(sp)+,d1/d2/d6
		move.l	#FX*36/10,d1
		bsr	.push
		move.w	#5,HitStop
		moveq	#SX_CUT,d0
		btst	#3,d2
		beq	.snd
		moveq	#SX_HEAVY,d0
		move.w	#8,HitStop
		move.w	#4,Shake
.snd		bsr	Sfx
		bra	.done
.knock		move.w	#S_KNOCK,f_state(a5)
		move.w	#1,f_stun(a5)
		move.l	#FX*36/10,f_vy(a5)
		tst.l	f_h(a5)
		bne	.kh
		move.l	#$100,f_h(a5)
.kh		move.l	#FX*22/10,d1
		tst.w	d6
		beq	.kr
		neg.l	d1
.kr		move.l	d1,f_vx(a5)
		moveq	#1,d0
		sub.w	d6,d0
		move.w	d0,f_face(a5)		; faellt nach hinten, Gesicht zum Gegner
		lea	A_Knock,a0
		bsr	StartAnim
		move.w	#9,HitStop
		move.w	#8,Shake
		moveq	#SX_HURT,d0
		bsr	Sfx
.done		move.l	(sp)+,a5
		rts
.push		tst.w	d6
		beq	.pr
		neg.l	d1
.pr		asr.l	#1,d1
		move.l	d1,f_push(a5)
		move.w	f_x(a5),d5		; am Rand weicht der Angreifer
		move.w	CamX,d7
		add.w	#30,d7
		cmp.w	d7,d5
		blt	.edge
		add.w	#VISW-60,d7
		cmp.w	d7,d5
		ble	.noedge
.edge		move.l	4(sp),a0
		neg.l	d1
		move.l	d1,f_push(a0)
.noedge		rts

; ---------------------------------------------------------------- Geschosse
BALLH		equ	62
ProjMove:	lea	Proj,a3
		lea	Fighter1,a5
		lea	Fighter2,a4
		bsr	.one
		lea	Proj+p_SIZE,a3
		lea	Fighter2,a5
		lea	Fighter1,a4
		bsr	.one
		lea	Proj,a3			; Schneeball gegen Feuerball
		lea	Proj+p_SIZE,a2
		tst.w	p_on(a3)
		beq	.x
		tst.w	p_on(a2)
		beq	.x
		move.w	p_x(a3),d0
		move.w	d0,d1
		sub.w	p_x(a2),d1
		add.w	#14,d1
		cmp.w	#28,d1
		bhi	.x
		clr.w	p_on(a3)
		clr.w	p_on(a2)
		moveq	#BALLH,d3
		moveq	#0,d4
		bsr	AddSpark
		moveq	#SX_HEAVY,d0
		bra	Sfx
.x		rts
.one		tst.w	p_on(a3)
		beq	.x
		addq.w	#1,p_anim(a3)
		move.l	p_vx(a3),d0
		add.l	d0,p_x(a3)
		move.w	p_x(a3),d0
		move.w	d0,d1
		sub.w	CamX,d1
		add.w	#30,d1
		cmp.w	#380,d1
		bhi	.off
		cmp.w	#S_KNOCK,f_state(a4)
		bge	.x
		move.w	f_x(a4),d1
		sub.w	d0,d1
		add.w	#18,d1
		cmp.w	#36,d1
		bhi	.x
		cmp.w	#BALLH+8,f_h(a4)	; drueber gesprungen?
		bgt	.x
		bsr	FrameTop
		add.w	f_h(a4),d5
		cmp.w	#BALLH-8,d5
		blt	.x
		clr.w	p_on(a3)
		moveq	#BALLH,d3
		moveq	#0,d6
		tst.l	p_vx(a3)
		bpl	.r
		moveq	#1,d6
.r		moveq	#11,d1
		moveq	#HF_HEAVY,d2
		movem.l	a3-a5,-(sp)
		bsr	ApplyHit
		movem.l	(sp)+,a3-a5
		rts
.off		clr.w	p_on(a3)
		rts

; d0 = x (Welt), d3 = Hoehe, d4 = Art (0 Treffer, 1 Klinge auf Klinge): Partikelstoss
AddSpark:	movem.l	d0-d4/a0-a1,-(sp)
		move.w	d0,a1
		neg.w	d3
		add.w	#FEET,d3
		moveq	#13,d2			; weisse Funken
		tst.w	d4
		bne	.w
		moveq	#14,d2			; Blut
.w		moveq	#15,d4
.n		lea	Bursts,a0
		move.w	BurstI,d0
		addq.w	#1,d0
		cmp.w	#NBURST,d0
		blt	.i
		moveq	#0,d0
.i		move.w	d0,BurstI
		mulu	#12,d0
		add.w	d0,a0
		move.w	a1,d0
		lsl.w	#5,d0
		move.w	d0,(a0)+		; x 11.5
		move.w	d3,d0
		lsl.w	#5,d0
		move.w	d0,(a0)+		; y 11.5
		bsr	Rnd
		and.w	#127,d0
		sub.w	#64,d0
		move.w	d0,(a0)+		; vx
		bsr	Rnd
		and.w	#127,d0
		sub.w	#100,d0
		move.w	d0,(a0)+		; vy
		bsr	Rnd
		and.w	#15,d0
		add.w	#14,d0
		move.w	d0,(a0)+		; Lebenszeit
		move.w	d2,(a0)
		dbf	d4,.n
		movem.l	(sp)+,d0-d4/a0-a1
		rts

BurstMove:	lea	Bursts,a0
		moveq	#NBURST-1,d7
.l		tst.w	8(a0)
		beq	.n
		subq.w	#1,8(a0)
		move.w	4(a0),d0
		add.w	d0,(a0)
		move.w	6(a0),d0
		add.w	d0,2(a0)
		cmp.w	#(FEET+3)*32,2(a0)	; Boden: liegen bleiben
		blt	.f
		move.w	#(FEET+3)*32,2(a0)
		clr.l	4(a0)
		bra	.n
.f		addq.w	#5,6(a0)
.n		lea	12(a0),a0
		dbf	d7,.l
		rts
