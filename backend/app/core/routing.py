def resolve_model(config, tenant):
    tenant_cfg = config["tenants"].get(tenant)
    if not tenant_cfg:
        raise ValueError(f"Unknown tenant: {tenant}")

    role = tenant_cfg["role"]
    return config["models"][role]