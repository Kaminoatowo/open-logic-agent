"""Clone or update the OpenLogic corpus via git."""
import subprocess

from .. import config


def ensure(update: bool = False) -> None:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    if config.CORPUS_DIR.exists():
        if update:
            subprocess.run(
                ["git", "-C", str(config.CORPUS_DIR), "pull", "--ff-only"],
                check=True,
            )
        return
    subprocess.run(
        ["git", "clone", "--depth", "1", config.OPENLOGIC_GIT, str(config.CORPUS_DIR)],
        check=True,
    )
