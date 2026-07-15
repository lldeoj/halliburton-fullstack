from app.models import application, release, approval, audit_log, enums


def test_models_package_exposes_domain_modules():
    assert application.Application is not None
    assert release.Release is not None
    assert approval.Approval is not None
    assert audit_log.AuditLog is not None
    assert enums.EnvEnum.PROD.value == "PROD"
