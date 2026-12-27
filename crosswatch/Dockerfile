# CrossWatch for Home Assistant
#
# This is a thin wrapper around the official upstream image. It does not
# fork or rebuild CrossWatch itself: the only addition is a small startup
# script that translates Home Assistant app options (/data/options.json)
# into the environment variables the upstream entrypoint already understands.
#
# To update CrossWatch, bump CROSSWATCH_VERSION below and "version" in
# config.yaml together (see ../tools/update_crosswatch.py).

ARG CROSSWATCH_VERSION=0.17.3
FROM ghcr.io/cenodude/crosswatch:${CROSSWATCH_VERSION}

COPY --chmod=0755 rootfs/usr/local/bin/ha-entrypoint.py /usr/local/bin/ha-entrypoint.py

# The upstream image's HEALTHCHECK, EXPOSE 8787 and VOLUME /config are
# inherited unchanged. Its entrypoint (/usr/local/bin/entrypoint.sh) is
# invoked by ha-entrypoint.py after the options have been applied.
ENTRYPOINT ["/usr/local/bin/ha-entrypoint.py"]
