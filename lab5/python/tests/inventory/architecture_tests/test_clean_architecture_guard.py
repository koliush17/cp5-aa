import importlib
import inspect
import pkgutil

from pytest_archon import archrule

from services.inventory.domain import exceptions
from services.inventory.domain.exceptions import DomainException
from services.inventory.infrastructure import acl

ROOT = "services.inventory"
INNER = f"{ROOT}.domain*", f"{ROOT}.application*"


def classes_in(layer: str):
    package = importlib.import_module(f"{ROOT}.{layer}")
    for info in pkgutil.iter_modules(package.__path__, f"{package.__name__}."):
        module = importlib.import_module(info.name)
        for _, cls in inspect.getmembers(module, inspect.isclass):
            if cls.__module__ == module.__name__:
                yield cls


def test_domain_does_not_depend_on_other_layers_or_orm():
    archrule("domain is pure").match(f"{ROOT}.domain*").should_not_import(
        f"{ROOT}.application*", f"{ROOT}.infrastructure*", f"{ROOT}.presentation*", "sqlalchemy*"
    ).check(ROOT)


def test_domain_has_no_public_setters():
    setters = [
        f"{cls.__name__}.{name}"
        for cls in classes_in("domain")
        for name, value in vars(cls).items()
        if isinstance(value, property) and value.fset
    ]
    assert setters == []


def test_domain_exceptions_inherit_domain_exception():
    classes = [c for _, c in inspect.getmembers(exceptions, inspect.isclass) if c.__module__ == exceptions.__name__]
    assert all(issubclass(c, DomainException) for c in classes)


def test_persistence_and_acl_are_not_imported_by_application_or_presentation():
    archrule("infrastructure is hidden").match(
        f"{ROOT}.application*", f"{ROOT}.presentation*"
    ).should_not_import(f"{ROOT}.infrastructure.persistence*", f"{ROOT}.infrastructure.acl*").check(
        ROOT, only_direct_imports=True
    )


def test_acl_modules_are_private():
    assert all(m.name.startswith("_") for m in pkgutil.iter_modules(acl.__path__))


def test_foreign_dto_does_not_leak_into_domain_or_application():
    archrule("no foreign DTO").match(*INNER).should_not_import(f"{ROOT}.infrastructure.acl*").check(ROOT)


def test_no_foreign_dto_type_names_in_domain_or_application():
    leaked = [c.__name__ for layer in ("domain", "application") for c in classes_in(layer) if c.__name__.endswith("_DTO")]
    assert leaked == []
