# Max' Blog

Built by GitHub Pages with Jekyll.

- Name and description: `_config.yml`
- About page: `about.md`
- New post: add `_posts/YYYY-MM-DD-title.md`. Posts dated in the future stay hidden until the next build after that date.
- Categories: set `category: Name` at the top of a post; the sidebar lists it automatically
- CV: `cv.md`
- Skills: one file per skill in `_skills/`; `order` sets its place in the list, and each entry under `experiences` is one expandable item
- Theses: the pages in `thesis/` and `bachelor-thesis/` are generated. Rebuild them with `tools/thesis/build.sh master <path to msc-thesis>` or `tools/thesis/build.sh bachelor <path to bachelors_thesis>`
- Colours and fonts: `assets/style.css`

Preview locally with `bundle install`, then `bundle exec jekyll serve`.
