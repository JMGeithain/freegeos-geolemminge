/* Host-Pruefstand fuer GeoLemminge: Levelmasken, Physik, Faehigkeiten. */
#include <stdio.h>
#include <string.h>
typedef unsigned char byte;
#include "../GeoLemminge/glogic.goh"
#include "glevelmask-host.h"

static unsigned char solidBuf[GL_MASKBYTES];
static unsigned char steelBuf[GL_MASKBYTES];
static GeoGame g;
static int checks, failures;

#define CHECK(cond,msg) do { checks++; if(!(cond)) { failures++; \
    printf("FEHLER Zeile %d: %s\n", __LINE__, msg); } } while(0)

static void fresh(short level)
{
    g.solid = solidBuf; g.steel = steelBuf;
    GlInit(&g, level, hostMasks[level][0], hostMasks[level][1]);
}

/* Flache Testlandschaft: Boden ab y=256, optional Wand/Stahl. */
static void flat(void)
{
    int x, y;
    fresh(20);
    memset(solidBuf, 0, sizeof(solidBuf));
    memset(steelBuf, 0, sizeof(steelBuf));
    for (y = 256; y < GL_H; y++)
        for (x = 0; x < GL_W; x++) GlSetBit(solidBuf, x, y, 1);
    g.spawned = g.initial; /* kein Nachschub im Test */
}

static GLix *put(short x, short y, int dir, int state)
{
    GLix *l = &g.lix[0];
    memset(&g.lix, 0, sizeof(g.lix));
    l->x = x; l->y = y; l->dir = (signed char)dir;
    l->state = (unsigned char)state;
    return l;
}

static void steps(int n) { while (n-- > 0) GlStep(&g); }

int main(void)
{
    int x, y, n, steelHit;
    GLix *l;

    /* --- Konvertierung: Masken der beiden Level --- */
    fresh(0);
    n = 0;
    for (y = 0; y < GL_H; y++) for (x = 0; x < GL_W; x++) n += GlSolid(&g,x,y);
    CHECK(n == 69072, "Builders: Zahl fester Punkte");
    n = 0;
    for (y = 0; y < GL_H; y++) for (x = 0; x < GL_W; x++) n += GlSteel(&g,x,y);
    CHECK(n == 9136, "Builders: Zahl Stahlpunkte");
    CHECK(GlSolid(&g,120,256), "Builders: Boden unter Eingang fest");
    CHECK(!GlSolid(&g,120,200), "Builders: Luft unter Eingang frei");
    CHECK(GlSolid(&g,448,176), "Builders: Podest unter Ausgang fest");
    fresh(20);
    CHECK(GlSolid(&g,100,256) && !GlSolid(&g,100,255), "Teststrecke: Boden");
    CHECK(GlSteel(&g,592,224), "Teststrecke: Stahlzaun");
    CHECK(GlSolid(&g,304,240) && !GlSteel(&g,304,240), "Teststrecke: Saeule zerstoerbar");

    /* --- Alle 21 Level (0.5): Masken, Masse, Start --- */
    {
        int lv;
        CHECK(GL_NLEVEL == 21, "21 Level");
        for (lv = 0; lv < GL_NLEVEL; lv++) {
            fresh(lv);
            n = 0;
            for (y = 0; y < g.levelH; y++)
                for (x = 0; x < g.levelW; x++) n += GlSolid(&g,x,y);
            CHECK(n == hostSolidCount[lv], "Level: Zahl fester Punkte");
            n = 0;
            for (y = 0; y < g.levelH; y++)
                for (x = 0; x < g.levelW; x++) n += GlSteel(&g,x,y);
            CHECK(n == hostSteelCount[lv], "Level: Zahl Stahlpunkte");
            CHECK(g.levelW > 0 && g.levelW <= 640 &&
                  g.levelH > 0 && g.levelH <= 400, "Level: Masse");
            CHECK(g.nHatch >= 1 && g.nGoal >= 1 &&
                  g.required >= 1 && g.required <= g.initial,
                  "Level: Eingaenge, Ausgaenge, Ziel");
            /* Jedes Level laeuft: Figuren erscheinen und
             * bleiben im Level (Torus-Naht inklusive). */
            steps(200);
            CHECK(g.spawned > 0, "Level: Figuren gespawnt");
            for (x = 0; x < GL_MAXLIX; x++) {
                if (g.lix[x].state == ST_OFF) continue;
                CHECK(g.lix[x].x >= 0 && g.lix[x].x < g.levelW,
                      "Level: Figur x im Level");
                if (g.torusY)
                    CHECK(g.lix[x].y >= 0 && g.lix[x].y < g.levelH,
                          "Level: Figur y im Torus-Level");
            }
        }
    }
    fresh(1);
    CHECK(g.supplies[SK_BASHER] == 30 && g.initial == 5 &&
          g.required == 5, "Horizontalbohrer: echte Vorraete");
    fresh(2);
    CHECK(g.supplies[SK_DIGGER] == 20 && g.initial == 20 &&
          g.required == 10 && g.nHatch == 2,
          "Vertikalgraeber: Vorraete und zwei Eingaenge");
    fresh(3);
    CHECK(g.supplies[SK_MINER] == 40 && g.initial == 5 &&
          g.required == 5, "Hacker: echte Vorraete");
    fresh(18);
    CHECK(g.initial == 80 && g.required == 60 &&
          g.supplies[SK_DIGGER] == 20, "Box of Tricks: 80 Figuren");
    steps(15 * 200);
    CHECK(g.spawned == 80, "Box of Tricks: alle 80 gespawnt");
    fresh(19);
    CHECK(g.nHatch == 30 && g.supplies[SK_BLOCKER] == 99 &&
          g.supplies[SK_EXPLODER] == 99,
          "Minefield: 30 Eingaenge, unendliche Vorraete als 99");
    steps(60);
    CHECK(g.spawned == 30, "Minefield: alle 30 gespawnt");
    fresh(20);
    CHECK(g.supplies[SK_EXPLODER] == 3,
          "Teststrecke: Explodierer-Testvorrat");
    /* Torus: Laeufer kommt links wieder herein, Faller oben. */
    fresh(12); /* Welcome to Space, Torus X und Y */
    CHECK(g.torusX && g.torusY && g.levelW == 384 &&
          g.levelH == 160, "Welcome to Space: Torus und Masse");
    memset(solidBuf, 0, sizeof(solidBuf));
    memset(steelBuf, 0, sizeof(steelBuf));
    for (x = 0; x < g.levelW; x++) GlSetBit(solidBuf, x, 100, 1);
    g.spawned = g.initial;
    l = put(382, 99, 1, ST_WALKER); steps(4);
    CHECK(l->x < 10 && l->state == ST_WALKER,
          "Torus X: Laeufer laeuft ueber die Naht");
    memset(solidBuf, 0, sizeof(solidBuf));
    l = put(100, 150, 1, ST_FALLER); steps(10);
    CHECK(l->state == ST_FALLER && l->y < 160,
          "Torus Y: Faller kommt oben wieder herein");
    /* Zwei Eingaenge: Figuren kommen abwechselnd, die rechte
     * laeuft nach links. */
    fresh(2); steps(16 + 15);
    CHECK(g.spawned == 2, "Vertikalgraeber: zwei Figuren gespawnt");
    CHECK(g.lix[0].x < 200 && g.lix[1].x > 400 && g.lix[1].dir == -1,
          "Rechter Eingang schickt nach links");

    /* --- Spawn, Fallen, Laufen, Ausgang --- */
    fresh(20); steps(16);
    CHECK(g.spawned == 1, "Spawn nach einer Sekunde");
    steps(30);
    CHECK(GlActive(&g) >= 1, "Figur aktiv nach Fall");
    flat(); l = put(100, 200, 1, ST_FALLER); steps(20);
    CHECK(l->state == ST_WALKER && l->y == 255, "Fallen und Landen");
    x = l->x; steps(10);
    CHECK(l->x > x, "Laufen nach rechts");
    flat(); l = put(520, 255, 1, ST_WALKER); steps(5);
    CHECK(g.saved == 1 && l->state == ST_EXITER, "Ausgang zaehlt Rettung");

    /* --- Toedliche Fallhoehe --- */
    flat(); l = put(100, 60, 1, ST_FALLER); steps(80);
    CHECK(g.dead == 1, "Hoher Fall ist toedlich");

    /* --- Wand und Stufe --- */
    flat();
    for (y = 224; y < 256; y++) for (x = 200; x < 232; x++) GlSetBit(solidBuf,x,y,1);
    l = put(190, 255, 1, ST_WALKER); steps(10);
    CHECK(l->dir == -1, "An hoher Wand umdrehen");
    flat();
    for (y = 248; y < 256; y++) for (x = 200; x < 260; x++) GlSetBit(solidBuf,x,y,1);
    l = put(190, 255, 1, ST_WALKER); steps(10);
    CHECK(l->y == 247 && l->x > 200, "Niedrige Stufe steigen");

    /* --- Blocker dreht andere um --- */
    flat(); l = put(150, 255, 1, ST_WALKER);
    g.lix[1].x = 170; g.lix[1].y = 255; g.lix[1].dir = 1;
    g.lix[1].state = ST_BLOCKER;
    steps(10);
    CHECK(l->dir == -1, "Blocker dreht Laeufer um");
    flat(); l = put(150, 255, 1, ST_WALKER);
    CHECK(GlAssign(&g, SK_BLOCKER, 150, 246) == 0 && l->state == ST_BLOCKER,
          "Blocker zuweisen");
    CHECK(g.supplies[SK_BLOCKER] == 2, "Blocker-Vorrat sinkt");

    /* --- Treppenbauer ergaenzt Gelaende --- */
    flat(); l = put(150, 255, 1, ST_WALKER);
    CHECK(GlAssign(&g, SK_BUILDER, 150, 246) == 0, "Builder zuweisen");
    steps(60);
    CHECK(l->y < 220, "Builder steigt Treppe hoch");
    CHECK(GlSolid(&g, 160, 254), "Treppenstufe ist fest");

    /* --- Basher entfernt Gelaende, Stahl bleibt --- */
    flat();
    for (y = 224; y < 256; y++) for (x = 200; x < 264; x++) GlSetBit(solidBuf,x,y,1);
    l = put(190, 255, 1, ST_WALKER);
    CHECK(GlAssign(&g, SK_BASHER, 190, 246) == 0, "Basher zuweisen");
    steps(120);
    CHECK(l->x > 240, "Basher tunnelt durch Wand");
    CHECK(!GlSolid(&g, 220, 245), "Basher-Tunnel ist offen");
    flat();
    for (y = 224; y < 256; y++) for (x = 200; x < 264; x++) {
        GlSetBit(solidBuf,x,y,1); GlSetBit(steelBuf,x,y,1);
    }
    l = put(190, 255, 1, ST_WALKER);
    GlAssign(&g, SK_BASHER, 190, 246); steps(30);
    CHECK(GlSolid(&g,220,245) && GlSteel(&g,220,245), "Stahl bleibt stehen");
    CHECK(l->state == ST_WALKER && l->dir == -1, "Basher dreht an Stahl um");

    /* --- Graeber und Miner --- */
    flat(); l = put(200, 255, 1, ST_WALKER);
    CHECK(GlAssign(&g, SK_DIGGER, 200, 246) == 0, "Digger zuweisen");
    steps(30);
    CHECK(l->y > 270 && !GlSolid(&g,200,260), "Digger graebt Loch");
    flat(); l = put(200, 255, 1, ST_WALKER);
    CHECK(GlAssign(&g, SK_MINER, 200, 246) == 0, "Miner zuweisen");
    steps(40);
    CHECK(l->x > 220 && l->y > 265, "Miner graebt diagonal");
    CHECK(!GlSolid(&g,225,262), "Miner-Tunnel ist offen");

    /* --- Entfernen meldet Stahl, ohne ihn zu loeschen --- */
    flat(); GlSetBit(steelBuf, 210, 260, 1);
    n = GlRemoveRect(&g, 200, 256, 220, 270, &steelHit);
    CHECK(n > 0 && steelHit && GlSolid(&g,210,260), "RemoveRect schont Stahl");

    /* --- Geaendertes Gelaenderechteck seit Levelstart (0.3) ---
     * Die UI malt beim Fensterwechsel nur diesen Ausschnitt
     * nach, statt die ganze Maske zu durchsuchen (Schwarz-
     * Neuaufbau in 0.2). Ohne Aenderung: changed == 0. */
    fresh(0);
    CHECK(!g.changed, "Nach Levelstart keine Gelaendeaenderung");
    flat(); l = put(200, 255, 1, ST_WALKER);
    GlAssign(&g, SK_DIGGER, 200, 246); steps(30);
    CHECK(g.changed && g.changeL <= 200 && g.changeR > 200 &&
          g.changeT <= 256 && g.changeB > 270,
          "Graeber-Aenderung im Rechteck seit Levelstart");
    CHECK((g.changeR - g.changeL) * (g.changeB - g.changeT) <
          GL_W * GL_H / 10,
          "Geaendertes Rechteck viel kleiner als ganze Maske");
    fresh(0);
    CHECK(!g.changed, "Neues Level setzt Aenderungsrechteck zurueck");

    /* --- Explodierer (0.4): Countdown, Krater, Stahl --- */
    flat(); l = put(200, 255, 1, ST_WALKER);
    CHECK(GlAssign(&g, SK_EXPLODER, 200, 246) == 0,
          "Explodierer zuweisen");
    CHECK(l->boom == 75 && l->state == ST_WALKER,
          "Countdown startet, Figur laeuft weiter");
    CHECK(g.supplies[SK_EXPLODER] == 2, "Explodierer-Vorrat sinkt");
    CHECK(GlAssign(&g, SK_EXPLODER, 200, 246) == -1,
          "Kein zweiter Countdown auf dieselbe Figur");
    steps(74);
    CHECK(l->state != ST_OFF && l->boom == 1, "Countdown laeuft");
    steps(1);
    CHECK(l->state == ST_OFF && g.dead == 1, "Explosion nach 5 Sekunden");
    CHECK(!GlSolid(&g, l->x, 260), "Krater im Gelaende");
    CHECK(g.changed, "Krater als Gelaendeaenderung gemerkt");
    /* Stahl im Krater bleibt heil. */
    flat();
    for (y = 256; y < 320; y++) for (x = 220; x < 280; x++) {
        GlSetBit(solidBuf,x,y,1); GlSetBit(steelBuf,x,y,1);
    }
    l = put(200, 255, 1, ST_WALKER);
    GlAssign(&g, SK_EXPLODER, 200, 246);
    l->boom = 1; steps(1);
    CHECK(GlSolid(&g,230,260) && GlSteel(&g,230,260),
          "Stahl bleibt im Krater heil");
    CHECK(!GlSolid(&g,200,260), "Zerstoerbares daneben ist weg");
    /* Countdown auch als Blocker. */
    flat(); l = put(200, 255, 1, ST_WALKER);
    GlAssign(&g, SK_BLOCKER, 200, 246);
    CHECK(GlAssign(&g, SK_EXPLODER, 200, 246) == 0 && l->boom == 75,
          "Explodierer auch auf Blocker");

    /* --- Gewinn / Verlust --- */
    flat(); g.initial = 1; g.spawned = 1; g.required = 1; g.saved = 1;
    memset(&g.lix, 0, sizeof(g.lix)); GlStep(&g);
    CHECK(g.finished && g.won, "Gewinn erkannt");
    flat(); g.initial = 1; g.spawned = 1; g.required = 1; g.saved = 0;
    memset(&g.lix, 0, sizeof(g.lix)); GlStep(&g);
    CHECK(g.finished && !g.won, "Verlust erkannt");

    /* --- Ganzes Testlevel laeuft ohne Absturz durch --- */
    fresh(20); steps(15 * 60);
    CHECK(g.spawned == 5, "Alle Figuren der Teststrecke gespawnt");

    /* --- Zeichenmessung fuer die Flackerfreiheit (0.2) ---
     * Simuliert das Tutorial-Level und misst je Physikschritt
     * die Vereinigungsflaeche aus alter und neuer Figuren-
     * flaeche in Fensterkoordinaten (Startfenster 624 x 392,
     * Spielfeld 592 x 296). In 0.1 kamen pro Schritt 1 Loesch-
     * Blit plus ein direktes Sprite je Figur auf den Bild-
     * schirm (plus Voll-Neuzeichnen alle 30 Schritte); in 0.2
     * ist es genau 1 fertiger Blit aus dem Bildpuffer. */
    {
        long areaSum = 0, areaMax = 0, activeSum = 0;
        int measured = 0, k;
        fresh(0);
        for (k = 0; k < 900; k++) {
            int l = 10000, t = 10000, r = -10000, b = -10000, pass;
            for (pass = 0; pass < 2; pass++) {
                int i;
                for (i = 0; i < GL_MAXLIX; i++) {
                    GLix *lx = &g.lix[i];
                    int fl, ft, fr, fb;
                    if (lx->state == ST_OFF) continue;
                    fl = 16 + (lx->x - 20) * 592 / 640;
                    fr = 16 + (lx->x + 20) * 592 / 640;
                    ft = 4 + (lx->y - 34) * 296 / 320;
                    fb = 4 + (lx->y + 4) * 296 / 320;
                    if (fl < l) l = fl;
                    if (ft < t) t = ft;
                    if (fr > r) r = fr;
                    if (fb > b) b = fb;
                }
                if (pass == 0) GlStep(&g);
            }
            if (r > l && b > t && GlActive(&g) > 0) {
                long area = (long)(r - l) * (b - t);
                areaSum += area;
                if (area > areaMax) areaMax = area;
                activeSum += GlActive(&g);
                measured++;
            }
        }
        printf("Zeichenmessung Tutorial: %d Schritte, im Mittel "
               "%.1f Figuren, geaenderte Flaeche im Mittel %.1f%% "
               "des Spielfelds, hoechstens %.1f%%; Bildschirm-"
               "Zeichenaufrufe je Schritt: 0.1 = 1 + Figuren "
               "(+ Vollbild alle 30), 0.2 = 1\n",
               measured,
               measured ? (double)activeSum / measured : 0,
               measured ? 100.0 * areaSum / measured / (592.0 * 296) : 0,
               100.0 * areaMax / (592.0 * 296));
        CHECK(measured > 300, "Zeichenmessung hat genug Schritte");
        CHECK(areaMax <= 592L * 296, "Geaenderte Flaeche bleibt im Spielfeld");
    }

    printf("%d Pruefungen, %d Fehler\n", checks, failures);
    return failures ? 1 : 0;
}
