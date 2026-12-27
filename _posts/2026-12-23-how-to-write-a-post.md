---
title: How to write a post
category: Blogging
---
This is an example post. Delete it once you have your own.

Add a file to `_posts` named `YYYY-MM-DD-some-title.md`, starting with:

```yaml
---
title: Some title
category: Rust
---
```

The category is up to you. A new one shows up in the sidebar by itself.

Everything below that is Markdown: **bold**, [links](https://www.markdownguide.org/basic-syntax/), lists and images.

> Quotes look like this.

## Code

```python
def greet(name):
    # highlighted automatically
    return f"Hello, {name}"
```

## Images

Put the file in `assets` and link to it with `![Description](/assets/photo.jpg)`.
