from accounts.models import PermissionModel



def generate_model_level_permissions(models, db_session):
    permissions = []
    actions = ['edit', 'add', 'read', 'delete']
    for model in models:
        for action in actions:
            permissions.append(
                {
                    "name": f"{action}_{model}",
                    "description": f"Can {action} {model}"
                }
            )
    db_session.execute(PermissionModel.__table__.insert(), permissions)
    db_session.commit()
    