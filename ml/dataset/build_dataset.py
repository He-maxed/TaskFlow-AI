"""Generate a synthetic demonstration dataset for task priority classification."""

import re
from pathlib import Path

import pandas as pd

DATASET_PATH = Path(__file__).resolve().parent / "tasks_priority_synthetic.csv"

_HIGH_EXAMPLES = [
    "Production database outage affecting customer checkout restore service immediately",
    "Critical security vulnerability CVE discovered in authentication middleware patch today",
    "Payment gateway returning 500 errors for live users hotfix urgent",
    "SSL certificate expires in 2 hours renew immediately to avoid downtime",
    "Server disk usage at 99 percent clean logs and expand volume urgently",
    "Data breach alert investigate unauthorized API access right now",
    "Main web application crashed after deployment rollback immediately",
    "Customer billing double charges detected stop batch job asap",
    "Compliance audit deadline tomorrow submit encrypted financial logs",
    "Core API latency spiked above 10 seconds causing timeouts fix urgently",
    "Primary PostgreSQL replica out of sync restore failover urgently",
    "User login broken in production fix session cookie bug immediately",
    "Regulatory filing due today before 5pm finalize and upload",
    "Memory leak crashing worker pods every 10 minutes hotfix required",
    "Firewall misconfiguration blocking partner webhooks resolve immediately",
    "Urgent client escalation contract renewal blocked on bug fix today",
    "Backup restore verification failed before disaster recovery drill",
    "Email delivery queue stuck password reset emails not sending",
    "Critical regression in order submission flow deploy patch now",
    "Incident postmortem action item prevent repeat outage before tonight",
    "Emergency database migration deadlock blocking all writes",
    "API rate limiter blocking legitimate mobile traffic urgently adjust",
    "Severe UI crash on checkout page blocking revenue",
    "Urgent legal review needed for vendor security addendum today",
    "Kubernetes cluster node down replace failing instance immediately",
    "Broken CORS header preventing frontend login in production",
    "Account lockout bug impacting enterprise customers resolve asap",
    "Alerting pipeline silent fix PagerDuty webhook integration urgently",
    "Zero-day dependency alert upgrade vulnerable package today",
    "Payroll export script failed right before Friday cutoff urgent",
]

_MEDIUM_EXAMPLES = [
    "Implement pagination and search filters on the task list view",
    "Refactor Django REST serializer to include category metadata",
    "Write unit tests for analytics aggregation queries this week",
    "Update onboarding guide with Docker Compose local setup steps",
    "Review pull request for Kanban drag and drop status updates",
    "Add index on user_id and deadline columns to speed up queries",
    "Prepare sprint demo slides for Friday stakeholder review",
    "Configure GitHub Actions workflow to run Ruff linting on PRs",
    "Migrate legacy form validation messages to Bootstrap alert styles",
    "Schedule quarterly dependency audit and upgrade minor packages",
    "Investigate intermittent slow query on reporting dashboard",
    "Add CSV export option for monthly productivity summary",
    "Coordinate with QA team on integration test coverage targets",
    "Design database schema diagram for updated notification module",
    "Set up staging environment variables and verify health endpoint",
    "Optimize container image size by switching to python slim base",
    "Implement category badge color selector in category manager",
    "Update API specification docs with error response examples",
    "Analyze customer feedback survey results from last release",
    "Add confirmation modal before deleting user task categories",
    "Tune connection pool settings for PostgreSQL in staging",
    "Write integration test covering Flask ML timeout fallback",
    "Audit access permissions on task detail and edit endpoints",
    "Create reusable pagination partial template for list pages",
    "Profile memory usage of ML inference worker under load",
    "Automate database backup cron verification script",
    "Update changelog and bump semantic version for next sprint",
    "Standardize logging format across Django and Flask services",
    "Add keyboard accessibility support for Kanban status dropdown",
    "Document rollback procedure in deployment guide",
]

_LOW_EXAMPLES = [
    "Tidy up old unused CSS classes in stylesheet when free",
    "Rename internal helper variable for slightly better readability",
    "Explore dark mode color palette ideas for future UI polish",
    "Organize personal bookmarks folder and archive old articles",
    "Update copyright year in footer template",
    "Research alternative icon libraries for optional dashboard polish",
    "Clean up completed demo tasks in local test account",
    "Adjust card border radius by 2px for visual consistency",
    "Add optional tooltip hint on analytics completion progress bar",
    "Draft wish list of nice-to-have keyboard shortcuts for backlog",
    "Read blog post about PostgreSQL 17 query planner improvements",
    "Reformat markdown table alignment in developer notes",
    "Experiment with custom font pairing for marketing landing page",
    "Archive resolved slack threads from last quarter",
    "Check if minor typo exists in developer onboarding FAQ",
    "Update avatar placeholder image resolution when convenient",
    "Sort requirements file comments alphabetically",
    "Review optional VS Code extension recommendations for team",
    "Brainstorm future gamification badges for completed tasks",
    "Clean temporary scratch notes from local workspace",
    "Test print stylesheet layout on task detail page",
    "Add subtle hover transition on navigation links",
    "Collect inspirational UI screenshots for next year redesign",
    "Verify favicon renders crisply on high DPI displays",
    "Review optional linting rules in ruff configuration",
    "Summarize optional conference talk notes for team wiki",
    "Tweak padding spacing inside footer copyright bar",
    "Check spelling in internal code comments",
    "Explore automated changelog formatting tools",
    "Add friendly empty state illustration idea to design backlog",
]

_MODIFIERS = [
    "",
    "this sprint",
    "for taskflow platform",
    "assigned to engineering",
]


def clean_text(text: str) -> str:
    """Normalize whitespace while preserving signal words."""
    return re.sub(r"\s+", " ", str(text).strip())


def build_synthetic_dataset(output_path: Path = DATASET_PATH) -> pd.DataFrame:
    """Create and save a balanced synthetic task priority dataset."""
    rows = []
    label_groups = [
        ("HIGH", _HIGH_EXAMPLES),
        ("MEDIUM", _MEDIUM_EXAMPLES),
        ("LOW", _LOW_EXAMPLES),
    ]
    for label, examples in label_groups:
        for base_text in examples:
            for mod in _MODIFIERS:
                combined = f"{base_text} {mod}".strip()
                rows.append({"text": clean_text(combined), "priority": label})

    df = pd.DataFrame(rows).drop_duplicates(subset=["text"]).reset_index(drop=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    dataframe = build_synthetic_dataset()
    print(f"Generated {len(dataframe)} synthetic rows at {DATASET_PATH}")
    print(dataframe["priority"].value_counts().to_dict())
