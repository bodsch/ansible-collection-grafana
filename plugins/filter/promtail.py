# python 3 headers, required if submitting to Ansible

import re

from ansible.plugins.test.core import version_compare
from ansible.utils.display import Display

display = Display()


class FilterModule:
    """ """

    def filters(self):
        return {
            "promtail_checksum": self.promtail_checksum,
            "promtail_supported_version": self.promtail_supported_version,
        }

    def promtail_checksum(self, data, program, os, arch):
        """ """
        display.v(f"bodsch.grafana.promtail_checksum(data, program: {program}, os: {os}, arch: {arch})")

        checksum = None

        if isinstance(data, list):
            # filter OS
            # linux = [x for x in data if re.search(r"{}-{}.*.zip".format(program, os), x)]
            # filter OS and ARCH
            checksum = [x for x in data if re.search(rf"{program}-{os}-{arch}.zip", x)][
                0
            ]

        if isinstance(checksum, str):
            checksum = checksum.split(" ")[0]

        display.v(f"= checksum: {checksum}")

        return checksum

    def promtail_supported_version(self, data: str | None = None):
        """ """
        display.v(f"bodsch.grafana.promtail_supported_version(data: {data})")

        if not data:
            data = "latest"

        if isinstance(data, str):
            if data == "latest":
                return False
            if version_compare(str(data), "3.6.12", ">"):
                return False

        return True
