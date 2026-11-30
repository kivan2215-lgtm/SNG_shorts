# Original chess inserts for SNG Comedy 027

The tabletop, turned boxwood and ebony pieces, glass of violet yogurt, mechanical clocks, clerk’s pad and split-flap results board are original 3D illustrations. The Blender scene and animated localization are included here. They contain no borrowed photography, logos or historical facsimiles.

## The question on the board

The second game in Baguio was played on 20 July 1978. Karpov had White. The pieces are set to the position after Black’s 24th move, taken from the game score. A glass arrived on the 25th move. Its precise position in relation to Karpov’s move is unrecorded. The graphic therefore marks a question floating above the board. No move or flavour is identified as a code.

- [Second game score](../archive/game2.pgn)
- [1978 championship record and downloadable PGN](https://www.mark-weeks.com/chess/7678%24wix.htm)

## The ruling

The contemporary report records the fixed service time as 7:15 p.m. The yogurt in the glass was violet. The teams’ arrangement called for advance notice to chief arbiter Lothar Schmid if something else would be served. The instruction is set on an original illustrated desk pad.

- [New York Times, 26 July 1978](https://www.nytimes.com/1978/07/26/archives/4th-chess-game-a-draw-but-not-on-yogurt-issue-no-yogurt-for-karpov.html)
- [Production fact-check and sources](../archive/SOURCES.md)

## The results

Karpov retained the title after 32 games. He won six, Korchnoi won five, and 21 were drawn. In the animation the cabinet’s upper row shows the players’ wins. The lower row shows the draws.

## Reproduction

Run `blender -b -t 2 -P tabletop.py` from this directory to rebuild the three lighting plates and screen projections. From the parent project import `frame` from `motion`. It accepts a shot key, normalized time between zero and one, and a Russian-language flag. The keys are `signal`, `rule` and `score`. `sample.py` generates a localized contact sheet. The bottom quarter of each vertical frame is available for master captions.
