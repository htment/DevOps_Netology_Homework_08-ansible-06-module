#!/usr/bin/python
# -*- coding: utf-8 -*-

from __future__ import absolute_import, division, print_function
__metaclass__ = type

DOCUMENTATION = r'''
---
module: my_own_module
short_description: Creates a text file on remote host
version_added: "1.0.0"
description:
  - This module creates a text file with specified content on the remote host.
options:
  path:
    description:
      - Path to the file to create on remote host
    required: true
    type: str
  content:
    description:
      - Content to write to the file
    required: true
    type: str
author:
  - Your Name (@yourGitHubHandle)
'''

EXAMPLES = r'''
- name: Create a file with content
  my_own_module:
    path: /tmp/test.txt
    content: "Hello World"
'''

RETURN = r'''
path:
  description: Path to the created file
  type: str
  returned: always
content:
  description: Content written to file
  type: str
  returned: always
'''

import os
from ansible.module_utils.basic import AnsibleModule

def run_module():
    module_args = dict(
        path=dict(type='str', required=True),
        content=dict(type='str', required=True)
    )

    result = dict(
        changed=False,
        path='',
        content=''
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True
    )

    path = module.params['path']
    content = module.params['content']
    result['path'] = path
    result['content'] = content

    # Check if file exists and has correct content
    if os.path.exists(path):
        try:
            with open(path, 'r') as f:
                existing_content = f.read()
            if existing_content == content:
                result['changed'] = False
                module.exit_json(**result)
        except:
            pass

    if module.check_mode:
        result['changed'] = True
        module.exit_json(**result)

    # Write file
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            f.write(content)
        result['changed'] = True
        module.exit_json(**result)
    except Exception as e:
        module.fail_json(msg="Failed to write file: {}".format(str(e)), **result)

def main():
    run_module()

if __name__ == '__main__':
    main()
