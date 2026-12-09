# bertro-web

My personal page at **[bertro.dev](https://bertro.dev/)**: one static HTML file and its assets, no
build.

```sh
python3 -m http.server 8080   # http://localhost:8080/
```

| Path          | What it is                                                 |
| ------------- | ---------------------------------------------------------- |
| `index.html`  | The page                                                   |
| `assets/`     | Photo, project icons, logo, Inter                          |
| `me/`         | The old address `/me/`, forwards to `/`                    |
| `404.html`    | What GitHub Pages shows for an address that does not exist |
| `CNAME`       | The domain GitHub Pages serves the page at                 |
| `robots.txt`  | Lets search engines in, names the sitemap                  |
| `sitemap.xml` | The one page; set `lastmod` when its content changes       |
| `.nojekyll`   | Files go out as they are, without Jekyll                   |

## Hosting

GitHub Pages, published from `main` (root): every push to `main` is live about a minute later.

Set up once:

1. GitHub → Settings → Pages → Source „Deploy from a branch", branch `main`, folder `/ (root)`.
   The custom domain `bertro.dev` comes from `CNAME`.
2. Cloudflare DNS for `bertro.dev`, all **DNS only** (grey cloud):
   - `CNAME` `@` → `root-bert.github.io` (Cloudflare flattens it to GitHub's addresses)
   - `CNAME` `www` → `root-bert.github.io`
3. Once GitHub shows the certificate: Settings → Pages → „Enforce HTTPS".

## License

All rights reserved: texts, photo and logos are mine. Inter (`assets/inter.woff2`) is under the
SIL Open Font License.
