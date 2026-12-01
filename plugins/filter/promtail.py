# python 3 headers, required if submitting to Ansible



import re

from ansible.utils.display import Display

display = Display()


class FilterModule:
    """ """

    def filters(self):
        return {
            "promtail_checksum": self.checksum,
        }

    def checksum(self, data, program, os, arch):
        """ """
        display.v(f"checksum(data, {program}, {os}, {arch})")

        checksum = None

        if isinstance(data, list):
            # filter OS
            # linux = [x for x in data if re.search(r"{}-{}.*.zip".format(program, os), x)]
            # filter OS and ARCH
            checksum = [
                x
                for x in data
                if re.search(rf"{program}-{os}-{arch}.zip", x)
            ][0]

        if isinstance(checksum, str):
            checksum = checksum.split(" ")[0]

        display.v(f"= checksum: {checksum}")

        return checksum
