"""`social-matter`: the general command line with the social networks registered."""

import sys

from graphdyn import cli

from . import networks  # noqa: F401  (registers the grouped networks)


def main(argv=None) -> int:
    return cli.main(argv, prog="social-matter", modules=("social_matter.networks",))


if __name__ == "__main__":
    sys.exit(main())
