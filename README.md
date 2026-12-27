# Max' Blog

Built by GitHub Pages with Jekyll.

- Name and description: `_config.yml`
- About page: `about.md`
- New post: add `_posts/YYYY-MM-DD-title.md`. Posts dated in the future stay hidden until the next build after that date.
- Categories: set `category: Name` at the top of a post; the sidebar lists it automatically
- CV: `cv.md`
- Thesis: the pages in `thesis/` are generated. Rebuild them with `tools/thesis/build.sh <path to msc-thesis>`
- Colours and fonts: `assets/style.css`

Preview locally with `bundle install`, then `bundle exec jekyll serve`.
