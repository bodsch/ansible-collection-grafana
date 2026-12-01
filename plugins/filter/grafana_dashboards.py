# python 3 headers, required if submitting to Ansible

import hashlib

from ansible.utils.display import Display

display = Display()


class FilterModule:
    """ """

    def filters(self):
        return {
            "sub_directories": self.sub_directories,
            "dashboard_hash": self.dashboard_hash,
        }

    def sub_directories(self, data, path_reduce, uniq=True):
        """ """
        display.v(
            f"bodsch.grafana.sub_directories(data: {data}, path_reduce: {path_reduce}, uniq: {uniq})"
        )

        file_list = []

        if isinstance(data, dict):
            files = data.get("files")

            if isinstance(files, list):
                for f in files:
                    file_list.append(
                        f.get("path", None).replace(f"{path_reduce}/", "").split("/")[0]
                    )

        if uniq:
            output = set()

            for x in file_list:
                output.add(x)

            file_list = []
            file_list = list(output)

        _ = file_list.sort()

        display.v(f"= result: {file_list}")

        return file_list

    def dashboard_hash(self, data: dict = {}):
        """ """
        display.v(f"bodsch.grafana.dashboard_hash(data: {data})")

        if isinstance(data, dict):
            """ """
            _url = data.get("url", "")
            _version = data.get("version", "")

            if len(_url) > 0 and len(_version) > 0:
                string = f"{_url}/{_version}"

                _bytes = string.encode("utf-8")
                hash = hashlib.sha256(_bytes)

                return hash.hexdigest()

        return None
