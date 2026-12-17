# StaticSiteGenerator

Build HTML pages from Markdown using Python 3.12 and the standard library.

## Build and preview

Run these commands from the repository root.

```sh
python3.12 -m unittest discover -s src
python3.12 src/main.py
PYTHON=python3.12 sh main.sh
```

Open [the home page](http://127.0.0.1:8888/) and [the nested article](http://127.0.0.1:8888/majesty/). Stop the preview with Ctrl+C. The preview rebuilds once before starting. Restart it after editing.

## Add a page

1. Write a UTF-8 file such as `content/notes/index.md`. Its first level-one heading supplies the title. A page without one uses the file or folder name, with Home for the front page.
2. Keep page assets beside that file and shared files under `static/`. Every file in these directories can become public. Avoid conflicting output paths.
3. Edit `template.html` to change the layout. Use `{{ Title }}` for the page title and `{{ Content }}` for rendered HTML.
4. Rebuild and visit `/notes/`. The build stages the site before replacing `public/`. Keep hand-written files outside this generated directory.

## Markdown subset

Separate paragraphs, headings, quotes and lists with blank lines. The renderer handles ATX headings, block quotes, flat ordered and unordered lists, triple-backtick code fences, inline code, asterisk emphasis, links and images. See the [article source](content/majesty/index.md) for examples.

Text and attributes are escaped. Use trusted sources and review link destinations yourself. This small parser does not validate URL schemes or implement full CommonMark nesting.
