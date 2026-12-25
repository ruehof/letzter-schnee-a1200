; ===========================================================================
;  L E T Z T E R   S C H N E E   -   Amiga 1200 (AGA, 68EC020, 2 MB Chip), PAL, 50 Bilder/s
;  Hauptprogramm.  a6 zeigt ueberall auf $dff000.
; ===========================================================================
		include	"build/equ.i"
		org	$5000
CAMMAX		equ	240
HPMAX		equ	96
VISW		equ	288
NFLAKES		equ	56
NBURST		equ	40
NDOTS		equ	NFLAKES+NBURST
BP		equ	WORK+4			; hinteres Playfield: 640 breit, 80 Bytes je Plane
FP		equ	BP+320*216		; vorderes Playfield: 672 breit, 84 Bytes je Plane
FROW		equ	336
BROW		equ	320
TAB		equ	WORK+TABOFS
TABKO		equ	TAB+GENB
PAL0		equ	TABKO+GENB		; 67 Copper-MOVEs Startpalette
PALKO		equ	PAL0+268
FACB		equ	PALKO+268
FACF		equ	FACB+432
MODEB		equ	FACF+432
REFLP		equ	MODEB+432		; Spiegelpalette (35 MOVEs fuer die CPU), dann KO-Palette
ENDLINE		equ	TOP+LINES+1		; ab hier gehoert die Zeit bis Zeile 48 dem Zeichnen

B_UP		equ	0
B_DOWN		equ	1
B_LEFT		equ	2
B_RIGHT		equ	3
B_A		equ	4
B_B		equ	5
S_IDLE		equ	0
S_WALK		equ	1
S_CROUCH	equ	2
S_JUMP		equ	3
S_ATK		equ	4
S_AIRATK	equ	5
S_HIT		equ	6
S_BLOCK		equ	7
S_SPIN		equ	8
S_KNOCK		equ	9			; ab hier unverwundbar
S_LIE		equ	10
S_GETUP		equ	11
S_WIN		equ	12
S_DEAD		equ	13
		rsreset
f_x		rs.l	1			; 16.16 Weltkoordinate
f_h		rs.l	1			; 16.16 Hoehe
f_vx		rs.l	1
f_vy		rs.l	1
f_anim		rs.l	1
f_atime		rs.w	1
f_frame		rs.w	1
f_state		rs.w	1
f_face		rs.w	1			; 0 rechts, 1 links
f_hp		rs.w	1
f_hpshow	rs.w	1
f_in		rs.w	1
f_old		rs.w	1
f_cmd		rs.w	1
f_hit		rs.w	1
f_stun		rs.w	1
f_qcf		rs.w	1
f_flash		rs.w	1
f_wins		rs.w	1
f_ctl		rs.w	1			; 0 Joystick 2/WASD, 1 Joystick 1/Cursor, 2 Computer
f_char		rs.w	1
f_aitime	rs.w	1
f_aiin		rs.w	1
f_push		rs.l	1
f_combo		rs.w	1
f_astart	rs.l	1
; fuer den Bildaufbau
f_sx		rs.w	1			; Bildschirm-x des Fusspunkts
f_top		rs.w	1			; oberste Bildschirmzeile
f_rows		rs.w	1
f_cols		rs.w	1
f_left		rs.w	1			; linke Kante
f_dat		rs.l	1
f_ext		rs.l	1
f_drawn		rs.l	1
f_SIZE		rs.b	0

Start:		lea	$dff000,a6
		lea	$4ff0,sp
		move.w	#$2700,sr
		moveq	#0,d0
		movec	d0,vbr
		moveq	#9,d0			; Befehlscache leeren und einschalten
		movec	d0,cacr
		lea	Bss,a0
		move.w	#(BssEnd-Bss)/2-1,d1
.bss		clr.w	(a0)+
		dbf	d1,.bss
		lea	$8.w,a0
		moveq	#61,d0
.v		move.l	#Dummy,(a0)+
		dbf	d0,.v
		move.l	#Vbi,$6c.w
		move.w	#1,Fighter2+f_char
; --- Laden: erst das Titelbild, dann unter dem Bild der Rest
		moveq	#T_TITLE,d2
		lea	P_TITLE,a0
		move.l	#L_TITLE,d3
		bsr	Load
		bsr	ShowTitle
		lea	TxtLoad,a0
		bsr	MenuText
		moveq	#T_DATA,d2
		lea	LOADTMP,a0
		move.l	#L_DATA,d3
		bsr	Load
		lea	LOADTMP,a0
		lea	DATA,a1
		move.l	#U_DATA,d0
		bsr	Depack
		moveq	#T_ST0,d2
		lea	P_ST0,a0
		move.l	#L_ST0,d3
		bsr	Load
		moveq	#T_ST1,d2
		lea	P_ST1,a0
		move.l	#L_ST1,d3
		bsr	Load
		moveq	#T_ST2,d2
		lea	P_ST2,a0
		move.l	#L_ST2,d3
		bsr	Load
		moveq	#T_CH0,d2
		lea	LOADTMP,a0
		move.l	#L_CH0,d3
		bsr	Load
		lea	LOADTMP,a0
		lea	R_CH0,a1
		move.l	#U_CH0,d0
		bsr	Depack
		moveq	#T_CH1,d2
		lea	LOADTMP,a0
		move.l	#L_CH1,d3
		bsr	Load
		lea	LOADTMP,a0
		lea	R_CH1,a1
		move.l	#U_CH1,d0
		bsr	Depack
		bsr	Mirror
		bsr	InitFlakes
		move.w	#$7fff,$9c(a6)
		move.w	#$2000,sr
		move.w	#$c020,$9a(a6)		; VBI an
		move.w	#$ff00,$34(a6)
		move.w	#1,MusicOn
		move.w	#1,MenuDirty
		move.w	#$ffff,JoyOld
		bra	MainLoop
Dummy:		move.w	#$7fff,$dff09c
		rte
Load:		add.w	#CODETRACKS+1,d2
		bra	LoadTracks

; ===========================================================================
;  Hauptschleife.  Nach der letzten sichtbaren Zeile: fertige Copperliste aktivieren,
;  Partikel/Geschosse/Anzeige in den Bitplanes aendern (Strahl ist unsichtbar),
;  danach Spiellogik und Bau der naechsten Copperliste parallel zur Anzeige.
; ===========================================================================
MainLoop:	move.w	Request,d0
		beq	.norq
		clr.w	Request
		subq.w	#1,d0
		bne	.fight
		clr.w	Mode
		bsr	ShowTitle
		move.w	#1,MenuDirty
		move.w	#$ffff,JoyOld
		clr.w	IdleT
		bra	.norq
.fight		bsr	StartStage
.norq
.early		bsr	Beam			; genau eine Runde je Bild
		cmp.w	#ENDLINE-1,d0
		bge	.early
.wait		bsr	Beam
		cmp.w	#ENDLINE,d0
		blt	.wait
		move.w	VbiCnt,d0
		move.w	d0,LoopVbi
		sub.w	LastVbi,d0		; ausgelassene Bilder zaehlen
		subq.w	#1,d0
		ble	.nodrop
		add.w	d0,PerfDrops
.nodrop		move.w	VbiCnt,LastVbi
		addq.w	#1,Frame
		tst.w	Mode
		bne	.game
		bsr	ReadInput
		bsr	GameLogic
		tst.w	MenuDirty
		beq	MainLoop
		clr.w	MenuDirty
		bsr	DrawMenu
		bra	MainLoop
.game		move.l	CurCop,$80(a6)
		move.w	CurBuf,Shown
		bsr	DrawAll
		eor.w	#1,CurBuf
		bne	.b1
		move.l	#COPA,CurCop
		bra	.b2
.b1		move.l	#COPB,CurCop
.b2		bsr	ReadInput
		bsr	GameLogic
		tst.w	Request
		bne	MainLoop
		bsr	FlakeMove
		bsr	BuildCop
		bsr	Beam			; Messung: Rasterzeilen seit Bildende
		move.w	VbiCnt,d1
		sub.w	LoopVbi,d1
		mulu	#312,d1
		add.w	d1,d0
		sub.w	#ENDLINE,d0
		move.w	d0,PerfLast
		cmp.w	PerfMax,d0
		ble	.nm
		move.w	d0,PerfMax
.nm		ext.l	d0
		add.l	d0,PerfSum
		addq.l	#1,PerfCnt
		bra	MainLoop

Beam:		move.l	$4(a6),d0
		lsr.l	#8,d0
		and.w	#$1ff,d0
		rts
BlitWait:	btst	#6,$2(a6)
.w		btst	#6,$2(a6)
		bne	.w
		rts

; ===========================================================================
;  LZ4-artiger Entpacker: a0 = gepackt, a1 = Ziel, d0 = entpackte Laenge
; ===========================================================================
Depack:		movem.l	d0-d4/a0-a3,-(sp)
		lea	0(a1,d0.l),a3
.tok		moveq	#0,d0
		move.b	(a0)+,d0
		move.w	d0,d1
		lsr.w	#4,d0
		and.w	#15,d1
		cmp.w	#15,d0
		bne	.l1
.l0		move.b	(a0)+,d2
		and.l	#$ff,d2
		add.l	d2,d0
		cmp.b	#255,d2
		beq	.l0
.l1		tst.l	d0
		beq	.nolit
.lit		move.b	(a0)+,(a1)+
		subq.l	#1,d0
		bne	.lit
.nolit		cmp.l	a3,a1
		bhs	.done
		moveq	#0,d3
		move.w	(a0)+,d3
		move.l	a1,a2
		sub.l	d3,a2
		and.l	#$ffff,d1
		cmp.w	#15,d1
		bne	.m1
.m0		moveq	#0,d2
		move.b	(a0)+,d2
		add.l	d2,d1
		cmp.b	#255,d2
		beq	.m0
.m1		addq.l	#4,d1
		cmp.w	#4,d3			; weit genug weg: in Langworten kopieren
		blo	.mb
		move.w	d1,d2
		and.w	#3,d2
		lsr.l	#2,d1
		beq	.mr
.ml		move.l	(a2)+,(a1)+
		subq.l	#1,d1
		bne	.ml
.mr		move.w	d2,d1
		beq	.tok
.mb		move.b	(a2)+,(a1)+
		subq.l	#1,d1
		bne	.mb
		bra	.tok
.done		movem.l	(sp)+,d0-d4/a0-a3
		rts

; ===========================================================================
;  Spiegelbilder aller Kampfbilder: 64-Bit-Zeilen umdrehen, Spalten tauschen
; ===========================================================================
Mirror:		lea	RevTab,a0
		moveq	#0,d0
.rt		move.w	d0,d1
		moveq	#7,d2
.rb		lsr.b	#1,d1
		addx.b	d3,d3
		dbf	d2,.rb
		move.b	d3,(a0)+
		addq.w	#1,d0
		cmp.w	#256,d0
		bne	.rt
		lea	Frames,a4
		bsr	.set
		lea	Frames+NFR*32,a4
.set		lea	NFR*16(a4),a5
		moveq	#NFR-1,d7
.one		move.l	8(a4),a0
		move.l	8(a5),a1
		move.w	(a4),d6
		moveq	#0,d5
		move.w	2(a4),d5
		addq.w	#1,d5
		lsl.w	#5,d5			; Bytes je Spalte (2 Sprites)
		cmp.w	#2,d6
		bne	.c1
		add.l	d5,a1
.c1		move.w	d5,d4
		lsr.w	#3,d4
		subq.w	#1,d4
		move.l	a1,a3
		lea	RevTab,a2
.q		bsr	.rev
		move.l	d1,d2
		bsr	.rev
		move.l	d1,(a3)+
		move.l	d2,(a3)+
		dbf	d4,.q
		sub.l	d5,a1
		subq.w	#1,d6
		bne	.c1
		lea	16(a4),a4
		lea	16(a5),a5
		dbf	d7,.one
		rts
.rev		moveq	#0,d0
		move.b	3(a0),d0
		move.b	0(a2,d0.w),d1
		lsl.w	#8,d1
		move.b	2(a0),d0
		move.b	0(a2,d0.w),d1
		swap	d1
		move.b	1(a0),d0
		move.b	0(a2,d0.w),d1
		lsl.w	#8,d1
		move.b	(a0),d0
		move.b	0(a2,d0.w),d1
		addq.l	#4,a0
		rts

		include	"src/title.i"
		include	"src/draw.i"
		include	"src/sys.i"
		include	"src/game.i"
PROGRESS	macro
		bsr	LoadProgress
		endm
		include	"src/loader.i"
; ===========================================================================
		include	"build/tables.i"
		even
Song:		incbin	"build/song.bin"
CopTempl:	incbin	"build/cop.bin"
Digits:		incbin	"build/digits.bin"
Font8:		incbin	"build/font8.bin"
		include	"build/texts.i"
		cnop	0,8
TCop:		incbin	"build/tcop.bin"
		cnop	0,8
NullSpr:	dc.l	0,0,0,0,0,0,0,0
NULLSMP:	dc.l	0
Seed:		dc.l	$12345679
CurCop:		dc.l	COPA
MusPos:		dc.l	Song
		cnop	0,8
Bss:
MenuSpr:	ds.b	4*(16+72*16+16)		; 4 Sprites, 64 breit, 72 hoch
Perf:
PerfLast:	ds.w	1
PerfMax:	ds.w	1
PerfDrops:	ds.w	1
PerfSum:	ds.l	1
PerfCnt:	ds.l	1
VbiCnt:		ds.w	1
LoopVbi:	ds.w	1
LastVbi:	ds.w	1
Frame:		ds.w	1
CurBuf:		ds.w	1
Shown:		ds.w	1
Request:	ds.w	1
MusicOn:	ds.w	1
MusTick:	ds.w	1
MusTrig:	ds.w	1
Chans:		ds.b	24
SfxReq:		ds.w	1
SfxPrioN:	ds.w	1
SfxPhase:	ds.w	1
SfxTime:	ds.w	1
SfxPer:		ds.w	1
SfxVol:		ds.w	1
SfxPtr:		ds.l	1
JoyA:		ds.w	1
JoyB:		ds.w	1
JoyOld:		ds.w	1
Ctl1Used:	ds.w	1
Keys:		ds.b	128
KeyAck:		ds.b	1
LastKey:	ds.b	1
Mode:		ds.w	1
Phase:		ds.w	1
PTime:		ds.w	1
LdCnt:		ds.w	1
Menu:		ds.w	1
MenuDirty:	ds.w	1
IdleT:		ds.w	1
Attract:	ds.w	1
Round:		ds.w	1
Opp:		ds.w	1
StageV:		ds.w	1
TimeSec:	ds.w	1
TimeSub:	ds.w	1
TimeShown:	ds.w	1
HudDirty:	ds.w	1
HitStop:	ds.w	1
Shake:		ds.w	1
ShakeV:		ds.w	1
Slow:		ds.w	1
KoFx:		ds.w	1
CamX:		ds.w	1
CamDraw:	ds.w	1
Front:		ds.w	1
TextId:		ds.w	1
TextOn:		ds.w	1
TextAdr:	ds.l	1
Cloud:		ds.w	1
WaveT:		ds.w	1
Fighter1:	ds.b	f_SIZE
Fighter2:	ds.b	f_SIZE
		rsreset
p_on		rs.w	1
p_x		rs.l	1
p_vx		rs.l	1
p_kind		rs.w	1
p_anim		rs.w	1
p_SIZE		rs.b	0
Proj:		ds.b	p_SIZE*2
ProjAdr:	ds.l	2			; gesicherter Hintergrund, 0 = keiner
BurstI:		ds.w	1
Bursts:		ds.b	12*NBURST
Flakes:		ds.w	4*NFLAKES
DotEnd:		ds.l	1
Dots:		ds.b	NDOTS*20
SB:		ds.w	220			; Scrollwert je Zeile in Viertelpixeln
SF:		ds.w	220
RevTab:		ds.b	256
		cnop	0,8
TextSave:	ds.b	34*160
ProjSave:	ds.b	2*6*128
BssEnd:
		if	BssEnd>COPA
		fail	"Programm zu gross"
		endc
