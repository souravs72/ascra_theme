from ascra_theme.services.theme import get_boot_payload


def boot_session(bootinfo):
	bootinfo.ascra_theme = get_boot_payload()
