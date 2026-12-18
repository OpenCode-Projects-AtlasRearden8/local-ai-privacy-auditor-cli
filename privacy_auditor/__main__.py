"""Allow running as `python -m privacy_auditor`."""

from privacy_auditor.cli import main
import sys

sys.exit(main())
