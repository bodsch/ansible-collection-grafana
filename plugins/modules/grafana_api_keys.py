#!/usr/bin/python3
# -*- coding: utf-8 -*-

# (c) 2022, Bodo Schulz <bodo@boone-schulz.de>

from __future__ import absolute_import, division, print_function

import json
import os
from pathlib import Path
from packaging.version import Version

import requests
from ansible.module_utils.basic import AnsibleModule
from ansible_collections.bodsch.core.plugins.module_utils.directory import (
    create_directory,
)
from ansible_collections.bodsch.grafana.plugins.module_utils.grafana_config import (
    read_config)
from ansible_collections.bodsch.grafana.plugins.module_utils.grafana import Grafana
from requests.exceptions import ConnectionError

# ---------------------------------------------------------------------------------------

DOCUMENTATION = """
module: grafana_api_keys
version_added: 1.0.0
author: "Bodo Schulz (@bodsch) <bodo@boone-schulz.de>"

short_description: TBD

description:
    - TBD
"""

EXAMPLES = """
"""

RETURN = """
"""

# ---------------------------------------------------------------------------------------


class GrafanaAPIKeys(object):
    """ """

    def __init__(self, module):
        """
        Initialize all needed Variables
        """
        self.module = module
        self.module.log("GrafanaAPIKeys::__init__()")

        self.state = module.params.get("state")
        self.grafana_url = module.params.get("grafana_url")
        self.grafana_admin = module.params.get("grafana_admin")
        self.grafana_api_keys = module.params.get("api_keys")

        self.grafana_admin_user = self.grafana_admin.get("username", None)
        self.grafana_admin_pass = self.grafana_admin.get("password", None)

        if not self.grafana_admin_user and not self.grafana_admin_pass:
            """
                read grafana.ini and get there security parts
            """
            grafana_config = read_config(module, "/etc/grafana/grafana.ini", "security")
            if grafana_config:
                self.grafana_admin_user = grafana_config.get("admin_user", None)
                self.grafana_admin_pass = grafana_config.get("admin_password", None)

        self.apikey_directory = f"{Path.home()}/.ansible/cache/grafana"

    def run(self):
        """
        runner
        """
        self.module.log("GrafanaAPIKeys::run()")

        result = dict(rc=0, failed=False, changed=False, msg="Grafana API keys ...")

        create_directory(self.apikey_directory)

        gr_authentication = dict(
            token=None,
            username=self.grafana_admin_user,
            password=self.grafana_admin_pass,
        )

        gr = Grafana(self.module, server=self.grafana_url, auth=gr_authentication)

        # gr_version = gr.grafana_version
        #
        # if (Version(gr_version.get("major_version", "12")) >= Version("12")):
        #     return dict(
        #         failed=True,
        #         changed=False,
        #         msg=f"Grafana Version {gr_version.get('major_version')} unterstützt keine API Keys mehr. Nutze bitte Service Accounts."
        #     )

        if self.state == "list":
            status_code, error, msg = gr.list_api_keys()

            if error:
                result = dict(
                    failed=True,
                    changed=False,
                    msg=msg
                )
            else:
                result = dict(
                    rc=0,
                    failed=False,
                    changed=False,
                    msg="Existing API Keys",
                    api_keys=msg,
                )

        if self.state == "manage":
            """ """
            res = {}
            self.module.log(
                msg=f" all      : {self.grafana_api_keys} / {type(self.grafana_api_keys)}"
            )

            present_keys = [
                v
                for v in self.grafana_api_keys
                if v.get("state", "present") == "present"
            ]
            absent_keys = [
                v
                for v in self.grafana_api_keys
                if v.get("state", "present") == "absent"
            ]
            # disabled_keys = [v for v in self.grafana_api_keys if v.get('state', "present") == "disabled"]

            # self.module.log(msg=f" present  : {present_keys}")
            # self.module.log(msg=f" absent   : {absent_keys}")
            # self.module.log(msg=f" disabled : {disabled_keys}")

            status_code, error, existing_api_keys = gr.list_api_keys()

            if error:
                return dict(failed=True, changed=False, result=existing_api_keys)

            existing_key_names = [d["name"] for d in existing_api_keys]
            existing_key_names_with_id = {d["name"]: d["id"] for d in existing_api_keys}

            # self.module.log(msg=f" - {existing_key_names}")

            for a in absent_keys:
                _name = a.get("name", None)
                if _name in existing_key_names:
                    _id = existing_key_names_with_id.get(_name)

                    error, msg = gr.remove_api_key(_id)
                    res[_name] = dict(
                        msg=msg, state="absent", failed=error, changed=True
                    )
                else:
                    res[_name] = dict(
                        msg=f"api key for {_name} not exists.",
                        state="absent",
                        failed=False,
                        changed=False,
                    )

            for p in present_keys:
                _name = p.get("name", None)

                if _name in existing_key_names:
                    res[_name] = dict(
                        msg=f"api key for {_name} already created.",
                        state="present",
                        failed=False,
                        changed=False,
                    )
                else:
                    error, msg = gr.create_api_key(p)
                    res[_name] = dict(result=msg, state="present", failed=error)

            self.module.log(msg=f" = {res}")

            changed = len({k: v for k, v in res.items() if v.get("changed")}) > 0
            failed = len({k: v for k, v in res.items() if v.get("failed")}) > 0

            self.module.log(msg=f" changed:  {changed}")
            self.module.log(msg=f" failed :  {failed}")

            result = dict(failed=failed, changed=changed, result=res)

        return result

    def save_keyfile(self, data):
        """
        {'id': 1, 'name': 'foo', 'key': 'eyJrIjoiOUtZd29iazRTQ3hsQ0RnbDFSZVpVY2FpZUI4ZEhsZHkiLCJuIjoiZm9vIiwiaWQiOjF9'}
        """
        self.module.log(f"GrafanaAPIKeys::save_keyfile(data: {data})")

        name = data.get("name", None)
        key = data.get("key", None)

        if name and key:
            file_name = os.path.join(self.apikey_directory, f"api_{name}.key")

            with open(file_name, "w") as f:
                f.write(key)

            return file_name

        return None


def main():
    """ """
    specs = dict(
        state=dict(default="list", choices=["list", "manage"]),
        grafana_url=dict(required=False, type="str", default="http://127.0.0.1:3000"),
        grafana_admin=dict(required=True, type="dict"),
        api_keys=dict(required=False, type="list"),
    )

    module = AnsibleModule(
        argument_spec=specs,
        supports_check_mode=False,
    )

    o = GrafanaAPIKeys(module)
    result = o.run()

    module.log(msg=f"= result: {result}")

    module.exit_json(**result)


# import module snippets
if __name__ == "__main__":
    main()
