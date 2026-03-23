
# Подготовка окружения

### Создание репозитория и клонирование Ansible
```

# Клонируем ansible
git clone https://github.com/ansible/ansible.git
cd ansible

sudo apt update
sudo apt install -y software-properties-common

# если нет 3.12 в репах — ставим из backports или собираем
sudo apt install -y python3.12 python3.12-venv python3.12-dev

python3.12 --version
```
![alt text](image-2.png)


```
cd ~/08-ansible-06-module/ansible
deactivate 2>/dev/null
rm -rf venv

```
# Виртуальное окружение
```
python3.12 -m venv venv
source venv/bin/activate
```
# Зависимости
```
pip install --upgrade pip
pip install -r requirements.txt
```
# Настройка Ansible dev env
## env setup
```
. hacking/env-setup
```
![alt text](image-3.png)

![alt text](image-1.png)
![alt text](image.png)


### Создание модуля

#### Создайте файл my_own_module.py:
```
cat > lib/ansible/modules/my_modules/my_own_module.py << 'EOF'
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
EOF
```
# Сделайте модуль исполняемым
```
chmod +x lib/ansible/modules/my_modules/my_own_module.py
```
Проверка module

```
ansible localhost -m my_own_module \
  -a "path=/tmp/test.txt content='hello world'" \
  -c local
```


Повтор:
```
ansible localhost -m my_own_module \
  -a "path=/tmp/test.txt content='hello world'" \
  -c local
```
![alt text](image-4.png)
модуль ОТРАБОТАЛ корректно:



# Выходим из venv
```
deactivate
```

```
mkdir -p my_own_namespace/yandex_cloud_elk/plugins/modules
cd my_own_namespace/yandex_cloud_elk

mkdir -p my_own_namespace/yandex_cloud_elk/plugins/modules
mkdir -p my_own_namespace/yandex_cloud_elk/roles/my_file_role/tasks
mkdir -p my_own_namespace/yandex_cloud_elk/roles/my_file_role/defaults
```

# Создание роли

my_own_namespace/yandex_cloud_elk/roles/my_file_role/defaults/main.yml

```
---
file_path: "/tmp/test_from_role.txt"
file_content: "Hello from role default"
```

my_own_namespace/yandex_cloud_elk/playbook.yml

```
---
- hosts: localhost
  gather_facts: false
  roles:
    - my_file_role
```

Создаём виртуальное окружение с этим Python
```
cd ~/08-ansible-06-module
python3.12 -m venv venv
source venv/bin/activate
python --version   # должно показать 3.12.2
```


## Устанавливаем Ansible в venv
```
pip install --upgrade pip
pip install ansible
ansible --version   # проверяем, что Ansible работает
```
## Создаем структуру collection+
```
cd ~/08-ansible-06-module
ansible-galaxy collection init my_own_namespace.yandex_cloud_elk
```

Переносим модуль в collection
```
# Создаем директорию для модулей внутри collection
mkdir -p my_own_namespace/yandex_cloud_elk/plugins/modules

# Копируем ваш модуль
cp plugins/modules/my_own_module.py my_own_namespace/yandex_cloud_elk/plugins/modules/
```


## Переносим роль в collection
```
mkdir -p my_own_namespace/yandex_cloud_elk/roles/my_file_role/tasks
mkdir -p my_own_namespace/yandex_cloud_elk/roles/my_file_role/defaults
```
```
cat > roles/my_file_role/defaults/main.yml <<'EOF'
---
file_path: "/tmp/test_from_role.txt"
file_content: "Hello from role default"
EOF
cat > roles/my_file_role/tasks/main.yml <<'EOF'
---
- name: Create file using custom module
  my_own_namespace.yandex_cloud_elk.my_own_module:
    path: "{{ file_path }}"
    content: "{{ file_content }}"
EOF
```
## Создаем playbook для теста роли
```
cat > my_own_namespace/yandex_cloud_elk/playbook.yml <<EOF
---
- hosts: localhost
  gather_facts: false
  connection: local
  roles:
    - my_file_role
EOF

```

Собираем collection в .tar.gz
```
cd my_own_namespace/yandex_cloud_elk
ansible-galaxy collection build
````
![alt text](image-5.png)

Устанавливаем collection из локального архива
```
ansible-galaxy collection install my_own_namespace-yandex_cloud_elk-1.0.0.tar.gz --force
```
![alt text](image-6.png)


#  Запускаем playbook на localhost
```
ansible-playbook playbook.yml -c local
```
![alt text](image-7.png)

# Для подробного вывода и отладки
```
ansible-playbook playbook.yml -c local -vvv
```# DevOps_Netology_Homework_08-ansible-06-module
