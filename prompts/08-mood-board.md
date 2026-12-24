# Mood board for a client

When you want to show a client how their system looks and feels: its screens, colours, type and every style in its theme.

## The prompt

```text
Make a mood board of this FileMaker solution for a client: one real screen, its colours and type, one example object for every named style in its theme, drawn as it really looks, and a few words on how it should feel. Only show colour codes the file actually holds, and use made-up names in any sample text.
```

## What you get

The top of a board: the real screen, the file's colours, type and how it should feel.

![Mood board: screen, colours, type and feel](images/08-mood-board-screen.png)

Further down, one object for every named style in the theme, with its hover and pressed states.

![Every named style in the theme](images/08-mood-board-styles.png)

## Notes

- Open the file in FileMaker Pro on its best-looking screen first. Boards built from a photo of a real screen were good every time; without one, the agent redraws the screen from the layout, and the result varies.
- "Only show colour codes the file actually holds" is the sentence that matters. Without it, most boards invented colours that aren't in the file.
- For a single screen instead, drop "one example object for every named style in its theme" and add "on one screen".
- Add "and save it as a PDF" if you want one.

Measured on 23 runs over two files in December 2026 (Claude Opus 5.5): with the colour sentence, no board showed an invented colour, and every board that asked for all the named styles drew all of them. The made-up-names clause has not been measured yet.

As a Claude Code command: `/fm-mood-board`
