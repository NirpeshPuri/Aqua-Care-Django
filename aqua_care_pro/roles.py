from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType


ROLE_DEFINITIONS = {
    "Cashier": {
        "apps_models": {
            "customers": ["customer"],
            "invoices": ["invoice", "invoiceline"],
            "payments": ["payment"],
            "products": ["product"],
            "brands": ["brand"],
        },
        "actions": ["view", "add", "change"],
    },
    "Technician": {
        "apps_models": {
            "customers": ["customer"],
            "services": ["serviceorder", "servicepart"],
            "warranties": ["warranty"],
            "products": ["product"],
            "returns": ["servicereturn"],
        },
        "actions": ["view", "add", "change"],
    },
    "Accountant": {
        "apps_models": {
            "customers": ["customer"],
            "invoices": ["invoice", "invoiceline"],
            "payments": ["payment"],
            "returns": ["productreturn", "servicereturn"],
            "suppliers": ["supplier"],
            "products": ["product"],
            "inventory": ["stockmovement"],
        },
        "actions": ["view", "add", "change"],
    },
}


def create_roles():
    for role_name, config in ROLE_DEFINITIONS.items():
        group, created = Group.objects.get_or_create(name=role_name)
        group.permissions.clear()
        perms = []
        for app_label, model_names in config["apps_models"].items():
            for model_name in model_names:
                try:
                    ct = ContentType.objects.get(app_label=app_label, model=model_name)
                except ContentType.DoesNotExist:
                    continue
                for action in config["actions"]:
                    codename = f"{action}_{model_name}"
                    try:
                        perms.append(Permission.objects.get(content_type=ct, codename=codename))
                    except Permission.DoesNotExist:
                        continue
        group.permissions.set(perms)
        print(f"Role '{role_name}' set with {len(perms)} permissions")