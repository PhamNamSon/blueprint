WORKSPACE_BASE = "/run/media/namson/workspace"
MODE_PERSONAL = "personal"
MODE_WORK = "work"
MODES = (MODE_PERSONAL, MODE_WORK)
CONFIG_CONTENT = {
    MODE_PERSONAL: "type: personal\n",
    MODE_WORK: "type: work\n",
}
WORK_EXCLUDE_LINE = ".design/"


def default_parent(mode: str) -> str:
    return f"{WORKSPACE_BASE}/{mode}"
