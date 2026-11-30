# The personal page (bertro.dev/me) as a small static-file container behind the Caddy of Slider's
# stack. No build: the files in me/ are served as they are.
FROM caddy:2
COPY Caddyfile /etc/caddy/Caddyfile
COPY me /srv/me
