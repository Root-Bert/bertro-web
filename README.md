# bertro-web

My personal page at **[bertro.dev/me](https://bertro.dev/me/)**: one static HTML file and its
assets in `me/`, no build.

```sh
caddy file-server --root . --listen :8080   # http://localhost:8080/me/
```

The page links to the rest of bertro.dev (`/impressum`, `/datenschutz`, `/slider/`), which comes
from the website, so those links only work on the live domain.

## Hosting

A small Caddy container (`Dockerfile`, `Caddyfile`) in the stack of Slider on my server. The
website's Caddy rules route `bertro.dev/me` to it, and the stack defines the `bertro-web` service.
Every push to `main` runs `.github/workflows/deploy.yml`. It checks the Caddyfile, builds the
image for the server's platform, copies this repository to `/opt/bertro-web` and runs
`deploy.sh --load` there, which swaps only this container. Secrets: `DEPLOY_HOST`,
`DEPLOY_SSH_KEY`, `DEPLOY_KNOWN_HOSTS`.

## License

All rights reserved: texts, photo and logos are mine. Inter (`me/assets/inter.woff2`) is under the
SIL Open Font License.
