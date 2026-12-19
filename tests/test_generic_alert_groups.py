# Copyright 2026 Canonical Ltd.
# See LICENSE file for licensing details.

from cosl.rules import HOST_METRICS_MISSING_RULE_NAME, generic_alert_groups


def _alert_names(rules):
    return [rule["alert"] for group in rules["groups"] for rule in group["rules"]]


def test_application_rules_include_host_down():
    # Pull-based scraping: Prometheus produces `up`, so `up < 1` means the host is unreachable.
    assert "HostDown" in _alert_names(generic_alert_groups.application_rules)


def test_remote_write_rules_omit_host_down():
    # Push-based (remote-write): a dead host makes `up` absent, and `up == 0` only means an
    # exporter is down, so HostDown would fire backwards. Only HostMetricsMissing is kept.
    names = _alert_names(generic_alert_groups.remote_write_rules)
    assert "HostDown" not in names
    assert names == [HOST_METRICS_MISSING_RULE_NAME]


def test_remote_write_rules_are_drop_in_for_application_rules():
    remote_write_groups = [g["name"] for g in generic_alert_groups.remote_write_rules["groups"]]
    application_groups = [g["name"] for g in generic_alert_groups.application_rules["groups"]]
    assert remote_write_groups == application_groups


def test_remote_write_rules_returns_a_copy():
    rules = generic_alert_groups.remote_write_rules
    rules["groups"][0]["rules"].clear()
    assert generic_alert_groups.remote_write_rules["groups"][0]["rules"]
