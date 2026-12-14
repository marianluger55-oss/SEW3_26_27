# Benötigt Pygame:  python -m pip install pygame-ce
import math
import random
from functools import lru_cache

import pygame

# ---------------------------------------------------------------- Einstellungen
SPALTEN = 24
ZEILEN = 18
FELD = 34               # Größe eines Feldes in Pixel
RAND = 32               # Abstand zwischen Spielfeld und Fensterrand
KOPFZEILE = 84          # Platz für die Punkteanzeige
START_TEMPO = 140       # Millisekunden pro Schritt (kleiner = schneller)
MIN_TEMPO = 60
FPS = 60

BREITE = SPALTEN * FELD + 2 * RAND
HOEHE = ZEILEN * FELD + KOPFZEILE + RAND
SPIELFELD = pygame.Rect(RAND, KOPFZEILE, SPALTEN * FELD, ZEILEN * FELD)

# Farben
KOPF_FARBE = (90, 255, 190)
MITTE_FARBE = (40, 170, 255)
ENDE_FARBE = (150, 80, 255)
FUTTER_FARBE = (255, 70, 110)
TOT_FARBE = (95, 100, 120)
WEISS = (240, 245, 255)
GRAU = (135, 145, 180)

RICHTUNGEN = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


# ---------------------------------------------------------------- Hilfsfunktionen
@lru_cache(maxsize=20000)     # gleiche Mischungen nicht neu berechnen
def mische(a, b, t):
    """Mischt zwei Farben: t=0 ergibt a, t=1 ergibt b."""
    t = max(0.0, min(1.0, t))
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def pixel(feld):
    """Rechnet ein Spielfeld (x, y) in den Pixel-Mittelpunkt um."""
    return (SPIELFELD.x + (feld[0] + 0.5) * FELD,
            SPIELFELD.y + (feld[1] + 0.5) * FELD)


# Fertige Bilder werden gemerkt, damit sie nicht in jedem Frame neu entstehen
kreis_speicher = {}
licht_speicher = {}


def kreis(radius, farbe):
    """Kreis mit glatten Kanten: vierfach groß zeichnen, dann verkleinern."""
    radius = max(1, round(radius * 2) / 2)
    schluessel = (radius, farbe)
    if schluessel not in kreis_speicher:
        groesse = math.ceil(radius) * 2 + 2
        bild = pygame.Surface((groesse * 4, groesse * 4), pygame.SRCALPHA)
        bild.fill((*farbe, 0))
        pygame.draw.circle(bild, farbe, (groesse * 2, groesse * 2), radius * 4)
        kreis_speicher[schluessel] = pygame.transform.smoothscale(
            bild, (groesse, groesse))
    return kreis_speicher[schluessel]


def licht(radius, farbe):
    """Weicher Lichtschein, der zum Hintergrund addiert wird."""
    radius = max(2, int(radius))
    schluessel = (radius, farbe)
    if schluessel not in licht_speicher:
        bild = pygame.Surface((radius * 2, radius * 2))
        for r in range(radius, 0, -1):
            staerke = (1 - r / radius) ** 2
            pygame.draw.circle(bild, mische((0, 0, 0), farbe, staerke),
                               (radius, radius), r)
        licht_speicher[schluessel] = bild
    return licht_speicher[schluessel]


@lru_cache(maxsize=8000)
def glied_bilder(radius, farbe):
    """Alle Schichten eines Körperglieds: Rand, dunkel, hell, Glanz, Schuppe."""
    return (kreis(radius + 1.5, mische(farbe, (0, 5, 30), 0.65)),
            kreis(radius, mische(farbe, (0, 10, 50), 0.38)),
            kreis(radius * 0.78, mische(farbe, (0, 10, 50), 0.1)),
            kreis(radius * 0.36, mische(farbe, WEISS, 0.3)),
            kreis(radius * 0.3, mische(farbe, (0, 10, 60), 0.6)))


def stempel(ziel, bild, x, y, modus=0):
    """Zeichnet ein Bild mit (x, y) als Mittelpunkt."""
    ziel.blit(bild, (round(x - bild.get_width() / 2),
                     round(y - bild.get_height() / 2)), special_flags=modus)


def stempel_liste(ziel, bilder):
    """Zeichnet viele (Bild, x, y) auf einmal, das ist viel schneller."""
    ziel.blits([(bild, (round(x - bild.get_width() / 2),
                        round(y - bild.get_height() / 2)))
                for bild, x, y in bilder], False)


def abrunden(punkte):
    """Rundet die Ecken einer Linie ab (Chaikin-Verfahren)."""
    for _ in range(3):
        neu = [punkte[0]]
        for (ax, ay), (bx, by) in zip(punkte, punkte[1:]):
            neu.append((ax * 0.75 + bx * 0.25, ay * 0.75 + by * 0.25))
            neu.append((ax * 0.25 + bx * 0.75, ay * 0.25 + by * 0.75))
        neu.append(punkte[-1])
        punkte = neu
    return punkte


def abtasten(punkte, abstand):
    """Liefert Punkte (x, y, Strecke) in gleichmäßigem Abstand auf der Linie."""
    ergebnis = []
    naechster = 0.0
    strecke = 0.0
    for (ax, ay), (bx, by) in zip(punkte, punkte[1:]):
        laenge = math.hypot(bx - ax, by - ay)
        while laenge > 0 and naechster <= strecke + laenge:
            t = (naechster - strecke) / laenge
            ergebnis.append((ax + (bx - ax) * t, ay + (by - ay) * t, naechster))
            naechster += abstand
        strecke += laenge
    return ergebnis, strecke


# ---------------------------------------------------------------- Fertige Bilder
def baue_hintergrund():
    bild = pygame.Surface((BREITE, HOEHE))
    for y in range(HOEHE):
        farbe = mische((16, 18, 42), (7, 8, 20), y / HOEHE)
        pygame.draw.line(bild, farbe, (0, y), (BREITE, y))
    stempel(bild, licht(420, (26, 20, 70)), 120, 60, pygame.BLEND_RGB_ADD)
    stempel(bild, licht(460, (8, 44, 62)), BREITE - 80, HOEHE - 80,
            pygame.BLEND_RGB_ADD)

    # Neonschein rund um das Spielfeld
    schein = pygame.Surface((BREITE, HOEHE))
    for i in range(22, 0, -1):
        pygame.draw.rect(schein, mische((0, 0, 0), (34, 60, 130), (1 - i / 22) ** 2),
                         SPIELFELD.inflate(i * 2, i * 2), border_radius=14 + i)
    bild.blit(schein, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    # Schachbrettmuster mit Verlauf
    brett = pygame.Surface(SPIELFELD.size)
    brett.fill((15, 20, 42))
    for x in range(SPALTEN):
        for y in range(ZEILEN):
            farbe = mische((22, 26, 54), (13, 22, 42),
                           (x / SPALTEN + y / ZEILEN) / 2)
            if (x + y) % 2 == 0:
                farbe = mische(farbe, (70, 90, 160), 0.09)
            pygame.draw.rect(brett, farbe,
                             (x * FELD + 1, y * FELD + 1, FELD - 2, FELD - 2),
                             border_radius=5)
    stempel(brett, licht(440, (16, 20, 38)), SPIELFELD.w / 2, SPIELFELD.h / 2,
            pygame.BLEND_RGB_ADD)
    bild.blit(brett, SPIELFELD)
    pygame.draw.rect(bild, (86, 130, 255), SPIELFELD.inflate(6, 6), 2,
                     border_radius=10)
    return bild


def baue_vignette():
    """Dunklere Ecken: klein berechnen und weich vergrößern."""
    b, h = 80, 64
    klein = pygame.Surface((b, h))
    for x in range(b):
        for y in range(h):
            abstand = math.hypot((x / b - 0.5) * 2, (y / h - 0.5) * 2)
            wert = int(255 * (1 - 0.45 * max(0, abstand - 0.55)))
            klein.set_at((x, y), (wert, wert, wert))
    return pygame.transform.smoothscale(klein, (BREITE, HOEHE))


def baue_kopf(farbe, augen):
    """Kopf mit Blick nach rechts, vierfach groß. augen: offen, zu oder tot."""
    g = 240
    m = g // 2
    bild = pygame.Surface((g, g), pygame.SRCALPHA)
    bild.fill((*farbe, 0))
    dunkel = mische(farbe, (0, 10, 40), 0.55)
    hell = mische(farbe, (255, 255, 255), 0.45)

    pygame.draw.ellipse(bild, dunkel, (m - 76, m - 70, 168, 140))
    pygame.draw.ellipse(bild, farbe, (m - 70, m - 63, 154, 126))
    pygame.draw.ellipse(bild, mische(farbe, hell, 0.5), (m - 52, m - 36, 116, 72))
    pygame.draw.ellipse(bild, hell, (m - 30, m - 18, 66, 36))

    for seite in (-1, 1):
        x, y = m + 28, m + seite * 42
        # Nasenloch
        pygame.draw.circle(bild, dunkel, (m + 68, m + seite * 16), 5)
        if augen == "tot":
            for dx in (-1, 1):
                pygame.draw.line(bild, (20, 20, 30), (x - 16 * dx, y - 16),
                                 (x + 16 * dx, y + 16), 9)
        elif augen == "zu":
            pygame.draw.circle(bild, farbe, (x, y), 24)
            pygame.draw.line(bild, dunkel, (x, y - 20), (x, y + 20), 8)
        else:
            pygame.draw.circle(bild, dunkel, (x, y), 28)
            pygame.draw.circle(bild, (250, 252, 255), (x, y), 24)
            pygame.draw.circle(bild, (255, 190, 50), (x + 5, y), 17)
            pygame.draw.ellipse(bild, (15, 15, 30), (x - 3, y - 8, 18, 16))
            pygame.draw.circle(bild, (255, 255, 255), (x + 1, y - 9), 5)
    return bild


def baue_futter():
    """Glänzende Beere mit Blatt, vierfach groß."""
    g = 200
    m = g // 2
    bild = pygame.Surface((g, g), pygame.SRCALPHA)
    bild.fill((*FUTTER_FARBE, 0))
    # Viele Kreise vom dunklen Rand zum hellen Glanzpunkt ergeben eine Kugel
    for i in range(52, 0, -1):
        t = 1 - i / 52
        farbe = mische((150, 10, 60), (255, 120, 140), t)
        pygame.draw.circle(bild, farbe, (m - int(t * 16), m + 8 - int(t * 18)), i)
    pygame.draw.ellipse(bild, (255, 225, 230), (m - 32, m - 24, 26, 18))
    pygame.draw.line(bild, (120, 80, 50), (m, m - 38), (m + 6, m - 60), 8)
    pygame.draw.ellipse(bild, (60, 170, 90), (m + 4, m - 66, 48, 24))
    pygame.draw.ellipse(bild, (120, 230, 140), (m + 10, m - 63, 34, 11))
    return bild


# ---------------------------------------------------------------- Partikel
class Partikel:
    def __init__(self, x, y, farbe, kraft):
        winkel = random.uniform(0, 2 * math.pi)
        tempo = random.uniform(0.2, 1) * kraft
        self.x, self.y = x, y
        self.vx = math.cos(winkel) * tempo
        self.vy = math.sin(winkel) * tempo
        self.farbe = farbe
        self.alter = 0.0
        self.dauer = random.uniform(0.4, 0.95)
        self.groesse = random.uniform(6, 13)

    def bewegen(self, dt):
        self.alter += dt
        bremse = 0.05 ** dt
        self.vx *= bremse
        self.vy = self.vy * bremse + 120 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    def zeichnen(self, ziel):
        rest = max(0.0, 1 - self.alter / self.dauer)
        stempel(ziel, licht(self.groesse * rest + 2, self.farbe),
                self.x, self.y, pygame.BLEND_RGB_ADD)
        if rest > 0.35:
            stempel(ziel, kreis(self.groesse * rest * 0.22, WEISS), self.x, self.y)


# ---------------------------------------------------------------- Spiel
class Snake:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake")
        self.fenster = pygame.display.set_mode(
            (BREITE, HOEHE), pygame.SCALED | pygame.RESIZABLE)
        self.szene = pygame.Surface((BREITE, HOEHE))
        self.uhr = pygame.time.Clock()

        schrift = "bahnschrift,segoeui,arial"
        self.schrift_titel = pygame.font.SysFont(schrift, 60, bold=True)
        self.schrift_zahl = pygame.font.SysFont(schrift, 38, bold=True)
        self.schrift_text = pygame.font.SysFont(schrift, 20)
        self.schrift_klein = pygame.font.SysFont(schrift, 14)

        self.hintergrund = baue_hintergrund()
        self.vignette = baue_vignette()
        self.futter_bild = baue_futter()
        self.kopf_bilder = {
            "offen": baue_kopf(KOPF_FARBE, "offen"),
            "zu": baue_kopf(KOPF_FARBE, "zu"),
            "tot": baue_kopf(TOT_FARBE, "tot"),
        }

        # Schwebende Lichtpunkte: x, y, Geschwindigkeit, Phase
        self.staub = [[random.uniform(0, BREITE), random.uniform(0, HOEHE),
                       random.uniform(4, 14), random.uniform(0, 6)]
                      for _ in range(40)]
        self.zeit = 0.0
        self.rekord = 0
        self.neues_spiel()
        self.zustand = "start"      # start, laeuft, pause oder vorbei

    def neues_spiel(self):
        x, y = SPALTEN // 2, ZEILEN // 2
        # Das erste Element der Liste ist der Kopf
        self.schlange = [(x, y), (x - 1, y), (x - 2, y), (x - 3, y)]
        self.altes_ende = (x - 4, y)
        self.richtung = (1, 0)
        self.eingaben = []          # gedrückte Richtungen, die noch offen sind
        self.punkte = 0
        self.zustand = "laeuft"

        # Nur für die Grafik
        self.fortschritt = 0.0      # 0..1: wie weit der aktuelle Schritt ist
        self.kopf_winkel = 0.0
        self.beulen = []            # gefressene Beeren wandern durch den Körper
        self.partikel = []
        self.texte = []             # aufsteigende "+1": [x, y, Alter]
        self.wackeln = 0.0
        self.blitz = 0.0
        self.overlay = 0.0
        self.punkte_puls = 0.0
        self.neues_futter()

    def neues_futter(self):
        freie_felder = [(x, y) for x in range(SPALTEN) for y in range(ZEILEN)
                        if (x, y) not in self.schlange]
        # Keine freien Felder mehr -> gewonnen
        self.futter = random.choice(freie_felder) if freie_felder else None
        self.futter_alter = 0.0

    def tempo(self):
        """Dauer eines Schritts in Sekunden, wird mit jedem Punkt kürzer."""
        return max(MIN_TEMPO, START_TEMPO - self.punkte * 3) / 1000

    # ------------------------------------------------------------ Steuerung
    def taste(self, taste):
        if taste == pygame.K_F11:
            pygame.display.toggle_fullscreen()
        elif taste == pygame.K_SPACE:
            if self.zustand == "vorbei":
                self.neues_spiel()
            elif self.zustand == "laeuft":
                self.zustand = "pause"
            else:
                self.zustand = "laeuft"
        elif taste in RICHTUNGEN and self.zustand in ("start", "laeuft"):
            self.zustand = "laeuft"     # am Startbildschirm geht es auch so los
            neu = RICHTUNGEN[taste]
            letzte = self.eingaben[-1] if self.eingaben else self.richtung
            # Gleiche Richtung ignorieren, Umdrehen um 180 Grad verbieten
            gegenteil = (-letzte[0], -letzte[1])
            if neu != letzte and neu != gegenteil and len(self.eingaben) < 2:
                self.eingaben.append(neu)

    # ------------------------------------------------------------ Spiellogik
    def schritt(self):
        if self.eingaben:
            self.richtung = self.eingaben.pop(0)

        kopf = (self.schlange[0][0] + self.richtung[0],
                self.schlange[0][1] + self.richtung[1])
        frisst = kopf == self.futter

        # Wenn nicht gefressen wird, rückt das Schwanzende weiter
        koerper = self.schlange if frisst else self.schlange[:-1]

        in_wand = not (0 <= kopf[0] < SPALTEN and 0 <= kopf[1] < ZEILEN)
        if in_wand or kopf in koerper:
            self.sterben()
            return

        self.altes_ende = self.schlange[-1]
        self.schlange = [kopf] + koerper

        if frisst:
            self.fressen(kopf)

    def fressen(self, feld):
        self.punkte += 1
        self.rekord = max(self.rekord, self.punkte)
        x, y = pixel(feld)
        for _ in range(34):
            farbe = random.choice([FUTTER_FARBE, (255, 170, 80), (255, 120, 200)])
            self.partikel.append(Partikel(x, y, farbe, 420))
        self.texte.append([x, y - 20, 0.0])
        self.beulen.append(0.0)
        self.punkte_puls = 1.0
        self.wackeln = max(self.wackeln, 0.15)
        self.neues_futter()
        if self.futter is None:
            self.zustand = "vorbei"

    def sterben(self):
        self.zustand = "vorbei"
        self.wackeln = 1.0
        self.blitz = 1.0
        for i, feld in enumerate(self.schlange[:60]):
            x, y = pixel(feld)
            for _ in range(20 if i == 0 else 4):
                farbe = random.choice([KOPF_FARBE, MITTE_FARBE, ENDE_FARBE])
                self.partikel.append(Partikel(x, y, farbe, 500))

    def aktualisieren(self, dt):
        self.zeit += dt

        if self.zustand == "laeuft":
            self.fortschritt += dt / self.tempo()
            while self.fortschritt >= 1 and self.zustand == "laeuft":
                self.fortschritt -= 1
                self.schritt()
            if self.zustand == "vorbei":
                self.fortschritt = 1.0      # am letzten Feld stehen bleiben

            # Kopf weich in die Bewegungsrichtung drehen
            ziel = math.atan2(self.richtung[1], self.richtung[0])
            diff = (ziel - self.kopf_winkel + math.pi) % (2 * math.pi) - math.pi
            self.kopf_winkel += diff * min(1, dt * 22)

            laenge = len(self.schlange) * FELD
            self.beulen = [b + dt * 420 for b in self.beulen if b < laenge]

        if self.zustand != "pause":
            self.futter_alter += dt
            for p in self.partikel:
                p.bewegen(dt)
            self.partikel = [p for p in self.partikel if p.alter < p.dauer]
            for t in self.texte:
                t[1] -= 45 * dt
                t[2] += dt
            self.texte = [t for t in self.texte if t[2] < 0.9]

        for s in self.staub:
            s[0] += math.sin(self.zeit * 0.5 + s[3]) * 8 * dt
            s[1] -= s[2] * dt
            if s[1] < -10:
                s[0], s[1] = random.uniform(0, BREITE), HOEHE + 10

        self.wackeln = max(0, self.wackeln - dt * 2)
        self.blitz = max(0, self.blitz - dt * 2.5)
        self.punkte_puls = max(0, self.punkte_puls - dt * 3)
        ziel = 0 if self.zustand == "laeuft" else 1
        self.overlay += (ziel - self.overlay) * min(1, dt * 7)

    # ------------------------------------------------------------ Grafik
    def zeichne_schlange(self, ziel):
        tot = self.zustand == "vorbei" and self.futter is not None
        t = self.fortschritt

        # Kopf und Ende gleiten zwischen den Feldern
        ecken = [pixel(f) for f in self.schlange]
        ende = pixel(self.altes_ende)
        kopf = tuple(a + (b - a) * t for a, b in zip(ecken[1], ecken[0]))
        ende = tuple(a + (b - a) * t for a, b in zip(ende, ecken[-1]))
        linie = abrunden([kopf] + ecken[1:] + [ende])
        punkte, laenge = abtasten(linie, 6)

        # Für jeden Punkt Dicke und Farbe bestimmen
        glieder = []
        for x, y, s in punkte:
            rest = max(0, laenge - s)
            radius = 13.5 * min(1, 0.25 + 0.75 * (rest / (FELD * 2.2)) ** 0.7)
            for b in self.beulen:
                if abs(s - b) > 60:
                    continue
                radius += 4.5 * math.exp(-((s - b) / 18) ** 2)
            anteil = round(s / laenge * 24) / 24        # wenige Farbstufen
            if tot:
                farbe = mische(TOT_FARBE, (50, 52, 70), anteil)
            elif anteil < 0.5:
                farbe = mische(KOPF_FARBE, MITTE_FARBE, anteil * 2)
            else:
                farbe = mische(MITTE_FARBE, ENDE_FARBE, anteil * 2 - 1)
            glieder.append((x, y, s, radius, farbe))
        glieder.reverse()       # vom Ende zum Kopf zeichnen

        # Weicher Schatten: Hintergrund unter der Schlange abdunkeln
        schatten = licht(24, (16, 16, 22))
        for x, y, *_ in glieder[::3]:
            stempel(ziel, schatten, x + 6, y + 9, pygame.BLEND_RGB_SUB)

        # Schein auf dem Boden
        if not tot:
            for x, y, s, r, farbe in glieder[::8]:
                stempel(ziel, licht(34, mische((0, 0, 0), farbe, 0.16)), x, y,
                        pygame.BLEND_RGB_ADD)

        # Mehrere Schichten übereinander ergeben einen runden Körper
        rand, dunkel, hell, glanz, schuppen = [], [], [], [], []
        for x, y, s, r, farbe in glieder:
            b = glied_bilder(round(r * 2) / 2, farbe)
            rand.append((b[0], x, y))
            if len(self.schlange) < 50 or s % 12 == 0:   # lange Schlange: sparen
                dunkel.append((b[1], x, y))
            hell.append((b[2], x - 1, y - 1.5))
            glanz.append((b[3], x - 2, y - 3.5))
            if s % 24 == 0 and 24 < s < laenge - 30:
                schuppen.append((b[4], x, y))
        for schicht in (rand, dunkel, hell, glanz, schuppen):
            stempel_liste(ziel, schicht)

        self.zeichne_kopf(ziel, kopf, tot)

    def zeichne_kopf(self, ziel, kopf, tot):
        x, y = kopf
        cos, sin = math.cos(self.kopf_winkel), math.sin(self.kopf_winkel)

        # Züngeln
        zunge = math.sin(self.zeit * 14) if self.zeit % 1.8 < 0.45 else -1
        if not tot and zunge > -0.6:
            lang = 18 + 10 * (zunge + 0.6)
            vorne = (x + cos * lang, y + sin * lang)
            pygame.draw.line(ziel, (255, 70, 110), (x, y), vorne, 3)
            for seite in (-0.6, 0.6):
                w = self.kopf_winkel + seite
                pygame.draw.line(ziel, (255, 70, 110), vorne,
                                 (vorne[0] + math.cos(w) * 7,
                                  vorne[1] + math.sin(w) * 7), 2)

        if tot:
            augen = "tot"
        elif self.zeit % 3.4 < 0.13:
            augen = "zu"
        else:
            augen = "offen"
        bild = pygame.transform.rotozoom(
            self.kopf_bilder[augen], -math.degrees(self.kopf_winkel), 0.25)
        stempel(ziel, bild, x, y)

    def zeichne_futter(self, ziel):
        if self.futter is None:
            return
        x, y = pixel(self.futter)
        # Beim Erscheinen kurz größer werden, danach pulsieren
        a = min(1, self.futter_alter / 0.35)
        groesse = 1 + 2.7 * (a - 1) ** 3 + 1.7 * (a - 1) ** 2
        groesse *= 1 + 0.06 * math.sin(self.zeit * 5)
        y += math.sin(self.zeit * 3) * 2

        stempel(ziel, licht(52 + 8 * math.sin(self.zeit * 5), (150, 25, 60)), x, y,
                pygame.BLEND_RGB_ADD)
        pygame.draw.ellipse(ziel, (8, 8, 22), (x - 10, pixel(self.futter)[1] + 11, 20, 6))
        bild = pygame.transform.rotozoom(
            self.futter_bild, math.sin(self.zeit * 2) * 6, max(0.02, 0.25 * groesse))
        stempel(ziel, bild, x, y)

        # Funken kreisen um die Beere
        for i in range(3):
            w = self.zeit * 2.2 + i * 2 * math.pi / 3
            stempel(ziel, licht(7, (255, 170, 150)), x + math.cos(w) * 21,
                    y + math.sin(w) * 21 * 0.75, pygame.BLEND_RGB_ADD)

    def zeichne_leuchten(self, ziel):
        """Bloom: helle Stellen verkleinern, weichzeichnen und dazurechnen."""
        klein = pygame.transform.scale(ziel, (BREITE // 4, HOEHE // 4))
        klein.fill((120, 120, 130), special_flags=pygame.BLEND_RGB_SUB)
        klein = pygame.transform.smoothscale(klein, (BREITE // 14, HOEHE // 14))
        ziel.blit(pygame.transform.smoothscale(klein, (BREITE, HOEHE)), (0, 0),
                  special_flags=pygame.BLEND_RGB_ADD)

    def text(self, ziel, schrift, inhalt, farbe, **position):
        bild = schrift.render(inhalt, True, farbe)
        ziel.blit(bild, bild.get_rect(**position))

    def zeichne_anzeige(self, ziel):
        mitte = KOPFZEILE // 2 - 2
        self.text(ziel, self.schrift_klein, "PUNKTE", GRAU,
                  midleft=(RAND, mitte - 20))
        zahl = self.schrift_zahl.render(
            str(self.punkte), True, mische(WEISS, (255, 190, 90), self.punkte_puls))
        zahl = pygame.transform.rotozoom(zahl, 0, 1 + 0.25 * self.punkte_puls)
        ziel.blit(zahl, zahl.get_rect(midleft=(RAND, mitte + 10)))

        self.text(ziel, self.schrift_klein, "REKORD", GRAU,
                  midright=(BREITE - RAND, mitte - 20))
        self.text(ziel, self.schrift_zahl, str(self.rekord), WEISS,
                  midright=(BREITE - RAND, mitte + 10))

        # Tempo-Balken mit Farbverlauf
        self.text(ziel, self.schrift_klein, "TEMPO", GRAU,
                  center=(BREITE // 2, mitte - 14))
        balken = pygame.Rect(0, 0, 260, 8)
        balken.center = (BREITE // 2, mitte + 8)
        pygame.draw.rect(ziel, (34, 38, 70), balken, border_radius=4)
        anteil = (START_TEMPO / 1000 - self.tempo()) / ((START_TEMPO - MIN_TEMPO) / 1000)
        for i in range(int(balken.w * (0.04 + 0.96 * anteil))):
            hoch = 8 if 2 < i < balken.w - 3 else 4
            pygame.draw.line(ziel, mische(KOPF_FARBE, ENDE_FARBE, i / balken.w),
                             (balken.x + i, balken.centery - hoch // 2),
                             (balken.x + i, balken.centery + hoch // 2 - 1))

    def zeichne_overlay(self, ziel):
        if self.overlay < 0.02:
            return
        # Spiel im Hintergrund unscharf und dunkler
        klein = pygame.transform.scale(ziel, (BREITE // 4, HOEHE // 4))
        klein = pygame.transform.smoothscale(klein, (BREITE // 10, HOEHE // 10))
        unscharf = pygame.transform.smoothscale(klein, (BREITE, HOEHE))
        unscharf.fill((125, 125, 145), special_flags=pygame.BLEND_RGB_MULT)
        unscharf.set_alpha(int(225 * self.overlay))
        ziel.blit(unscharf, (0, 0))

        if self.zustand == "vorbei":
            gewonnen = self.futter is None
            titel = "GEWONNEN!" if gewonnen else "GAME OVER"
            farbe = KOPF_FARBE if gewonnen else FUTTER_FARBE
            zeile = f"{self.punkte} Punkte   ·   Rekord {self.rekord}"
            knopf = "Neues Spiel"
        elif self.zustand == "pause":
            titel, farbe = "PAUSE", MITTE_FARBE
            zeile, knopf = f"{self.punkte} Punkte", "Weiter"
        elif self.zustand == "start":
            titel, farbe = "SNAKE", KOPF_FARBE
            zeile, knopf = "Pfeiltasten oder WASD   ·   F11 Vollbild", "Start"
        else:
            return      # Spiel läuft wieder, nur die Unschärfe blendet aus

        # Glaskarte
        karte = pygame.Surface((520, 270), pygame.SRCALPHA)
        flaeche = karte.get_rect()
        pygame.draw.rect(karte, (20, 24, 54, 215), flaeche, border_radius=26)
        pygame.draw.rect(karte, (*farbe, 150), flaeche, 2, border_radius=26)
        karte.set_alpha(int(255 * self.overlay))
        mx = SPIELFELD.centerx
        my = SPIELFELD.centery + (1 - self.overlay) * 40
        stempel(ziel, licht(300, mische((0, 0, 0), farbe, 0.3 * self.overlay // 0.03 * 0.03)),
                mx, my, pygame.BLEND_RGB_ADD)
        stempel(ziel, karte, mx, my)

        if self.overlay < 0.4:
            return
        # Titel mit Leuchten
        bild = self.schrift_titel.render(titel, True, farbe)
        rahmen = pygame.Surface((bild.get_width() + 80, bild.get_height() + 60))
        rahmen.blit(bild, (40, 30))
        b, h = rahmen.get_size()
        schein = pygame.transform.smoothscale(
            pygame.transform.smoothscale(rahmen, (b // 12, h // 12)), (b, h))
        stempel(ziel, schein, mx, my - 70, pygame.BLEND_RGB_ADD)
        stempel(ziel, self.schrift_titel.render(titel, True, mische(farbe, WEISS, 0.55)),
                mx, my - 70)
        self.text(ziel, self.schrift_text, zeile, (190, 200, 230), center=(mx, my))

        # Pulsierender Knopf
        puls = 0.5 + 0.5 * math.sin(self.zeit * 4)
        knopf_bild = self.schrift_text.render(f"Leertaste  –  {knopf}", True, (12, 16, 36))
        rechteck = knopf_bild.get_rect(center=(mx, my + 74)).inflate(56, 26)
        pygame.draw.rect(ziel, mische(farbe, WEISS, 0.15 + 0.25 * puls), rechteck,
                         border_radius=rechteck.h // 2)
        stempel(ziel, knopf_bild, mx, my + 74)

    def zeichnen(self):
        szene = self.szene
        szene.blit(self.hintergrund, (0, 0))
        for x, y, _, phase in self.staub:
            hell = 0.2 + 0.15 * round(2 * math.sin(self.zeit + phase)) / 2
            stempel(szene, licht(9, mische((0, 0, 0), (120, 160, 255), hell)), x, y,
                    pygame.BLEND_RGB_ADD)

        self.zeichne_futter(szene)
        self.zeichne_schlange(szene)
        for p in self.partikel:
            p.zeichnen(szene)
        self.zeichne_leuchten(szene)

        for x, y, alter in self.texte:
            bild = self.schrift_zahl.render("+1", True, (255, 220, 130))
            bild.set_alpha(int(255 * (1 - alter / 0.9)))
            stempel(szene, bild, x, y)
        szene.blit(self.vignette, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        if self.blitz > 0:
            szene.fill((int(150 * self.blitz), int(25 * self.blitz), int(45 * self.blitz)),
                       special_flags=pygame.BLEND_RGB_ADD)
        self.zeichne_anzeige(szene)
        self.zeichne_overlay(szene)

        # Bildschirmwackeln
        staerke = self.wackeln ** 2 * 16
        self.fenster.fill((7, 8, 20))
        self.fenster.blit(szene, (random.uniform(-staerke, staerke),
                                  random.uniform(-staerke, staerke)))

    def starten(self):
        while True:
            dt = min(self.uhr.tick(FPS) / 1000, 0.05)
            for ereignis in pygame.event.get():
                if ereignis.type == pygame.QUIT:
                    pygame.quit()
                    return
                if ereignis.type == pygame.KEYDOWN:
                    self.taste(ereignis.key)
            self.aktualisieren(dt)
            self.zeichnen()
            pygame.display.flip()


if __name__ == "__main__":
    Snake().starten()
