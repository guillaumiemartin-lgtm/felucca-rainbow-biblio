# SPDX-License-Identifier: GPL-3.0-only
"""The note at the top of this fork's pages: whose work Rainbow mode is, and what this version adds (Biblio).
make_rainbow_pages.py puts it under the stripe of each landing page and, shorter, of each installer.
In the pages' own colors and shapes. French where the page is French, English on the others."""
ORIGINAL = "https://joshbartlettband-web.github.io/felucca-rainbow/"
FELUCCA = "https://github.com/hugelton/Felucca"

WORDS = {
    "en": {
        "title": "This is a fork of Rainbow mode",
        "credit": f'All this wonderful work is by <a href="{ORIGINAL}">Josh Bartlett</a>, built on <a href="{FELUCCA}">Felucca</a> '
                  "by Leo Kuroshita. Thank you both! We only added one thing, for a little girl who wanted to keep more than one song.",
        "adds": "What we add: Biblio, the song library",
        "one": "Keep 8 songs", "one_p": "Each song goes into its own colored book. They stay when the FM-1 is off.",
        "two": "Play them in a row", "two_p": "Press a book's key and it joins the train. PLAY starts it.",
        "how": "Hold <b>SAVE</b> for 2 seconds to go to Biblio, and again to come back. To delete a song there, choose its book with <b>OCT-</b> or <b>OCT+</b> and hold <b>REC</b> for 2 seconds.",
        "warn": "The songs take the place of project 4 in the full Felucca. This version is unofficial and still new: please send its "
                'bugs <a href="https://github.com/@REPO@">to us</a>, not to Josh.',
        "film": "How the song library works, a minute and a half with captions", "alt1": "A song put away in a red book", "alt2": "Four songs playing as a train",
    },
    "fr": {
        "title": "Ceci est un fork de Rainbow mode",
        "credit": f'Tout ce super travail est de <a href="{ORIGINAL}fr/">Josh Bartlett</a>, à partir de <a href="{FELUCCA}">Felucca</a> '
                  "de Leo Kuroshita. Merci à eux ! Nous n'avons ajouté qu'une chose, pour une petite fille qui voulait garder plusieurs chansons.",
        "adds": "Ce qu'on ajoute : Biblio, la bibliothèque de chansons",
        "one": "Garder 8 chansons", "one_p": "Chaque chanson a son livre de couleur. Elles restent là quand on éteint le FM-1.",
        "two": "Les jouer à la suite", "two_p": "La touche d'un livre l'ajoute au petit train. PLAY le fait partir.",
        "how": "Maintiens <b>SAVE</b> 2 secondes pour aller voir Biblio, et pareil pour revenir. Pour supprimer une chanson, choisis son livre avec <b>OCT-</b> ou <b>OCT+</b>, puis maintiens <b>REC</b> 2 secondes.",
        "warn": "Les chansons prennent la place du projet 4 du Felucca complet. Cette version est non officielle et toute neuve : "
                'en cas de souci, écrivez-<a href="https://github.com/@REPO@">nous</a>, pas à Josh.',
        "film": "Comment marche la bibliothèque, une minute et demie, sous-titres en anglais", "alt1": "Une chanson rangée dans un livre rouge", "alt2": "Quatre chansons jouées en petit train",
    },
}

STYLE = """<style>
  .fork { max-width: 920px; margin: 20px auto 0; padding-inline: 16px; text-align: left; }
  .fork > div { padding: 20px; border-radius: 22px; background: var(--panel); box-shadow: inset 0 0 0 2px var(--purple); font: 17px/1.5 var(--font); color: var(--ink); }
  .fork h2 { margin: 0 0 6px; font-size: 1.5rem; line-height: 1.15; color: var(--ink); }
  .fork h3 { margin: 20px 0 10px; font-size: 1.15rem; line-height: 1.2; color: var(--yellow); }
  .fork p { margin: 0; color: var(--soft); max-width: none; font-size: 1rem; }
  .fork a { color: var(--yellow); }
  .fork p b { color: var(--ink); }
  .fork ul { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin: 0 0 14px; padding: 0; list-style: none; }
  .fork li { margin: 0; padding: 12px; border-radius: 14px; background: var(--panel-2); }
  .fork li img { display: block; width: 100%; max-width: 240px; height: auto; margin: 0 auto 10px; border-radius: 10px; image-rendering: pixelated; }
  .fork li b { display: block; color: var(--ink); line-height: 1.25; }
  .fork li p { font-size: .95rem; line-height: 1.4; }
  .fork video { display: block; width: 100%; max-width: none; max-height: none; margin: 0; height: auto; aspect-ratio: 16 / 9; border-radius: 14px; background: var(--bg); }
  .fork video + .small { margin: 6px 0 14px; }
  .fork .small { margin-top: 10px; font-size: .9rem; color: var(--dim); }
  .fork.slim { max-width: 640px; }
  .fork.slim h2 { font-size: 1.25rem; }
  .fork.slim li { padding: 8px 8px 10px; text-align: center; }
  .fork.slim li img { max-width: 150px; margin-bottom: 6px; }
  .fork.slim h3 { margin: 14px 0 8px; font-size: 1.05rem; }
  @media (max-width: 420px) { .fork > div { padding: 16px; } .fork ul { gap: 10px; } .fork li { padding: 8px; } }
</style>
"""


def note(lang, full, up):
    """the note's HTML: lang, full or the installer's short one, up: the way to the site's root"""
    code = lang if lang in WORDS else "en"
    w = WORDS[code]

    def pic(name, alt):
        return f'<img src="{up}biblio/{name}-{code}.png" width="480" height="480" alt="{alt}">'

    def text(key):                                               # (the installer: short, so its button stays near)
        return f"<p>{w[key]}</p>" if full else ""

    film = f"""
  <video controls playsinline preload="none" poster="{up}biblio/poster.png" aria-label="{w['film']}"><source src="{up}biblio/biblio.mp4" type="video/mp4"></video>
  <p class="small">{w['film']}</p>""" if full else ""
    return f"""{STYLE}<aside class="fork{"" if full else " slim"}" lang="{code}" aria-label="{w['title']}"><div>
  <h2>{w['title']}</h2>
  <p>{w['credit']}</p>
  <h3>{w['adds']}</h3>
  <ul>
    <li>{pic('saved', w['alt1'])}<b>{w['one']}</b>{text('one_p')}</li>
    <li>{pic('train', w['alt2'])}<b>{w['two']}</b>{text('two_p')}</li>
  </ul>{film}
  <p>{w['how']}</p>
  <p class="small">{w['warn']}</p>
</div></aside>
"""


def add(html, lang, full, up):
    mark = '<div class="stripe"></div>'
    if html.count(mark) != 1:
        raise SystemExit(f"fork_note: the page ({lang}) needs its stripe once; it has {html.count(mark)}")
    return html.replace(mark, mark + "\n" + note(lang, full, up))
