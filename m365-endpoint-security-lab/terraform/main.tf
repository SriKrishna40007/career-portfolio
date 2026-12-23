# Entra ID Conditional Access baseline for a Microsoft 365 developer / trial tenant.
# All policies start in report-only mode. Switch to "enabled" only after reviewing sign-in logs.
# Needs Entra ID P1 (included in the M365 E5 developer/trial tenant). Auth: az login with a Global Admin.
terraform {
  required_providers {
    azuread = { source = "hashicorp/azuread", version = "~> 2.53" }
  }
}

provider "azuread" {}

variable "policy_state" {
  description = "enabledForReportingButNotEnforced | enabled | disabled"
  type        = string
  default     = "enabledForReportingButNotEnforced"
}

locals {
  global_admin_role = "62e90394-69f5-4237-9190-012177145e10" # Global Administrator role template id
}

# Two emergency (break-glass) accounts go in this group and are excluded from every policy.
resource "azuread_group" "breakglass" {
  display_name     = "CA-Exclude-BreakGlass"
  security_enabled = true
  description      = "Emergency access accounts excluded from Conditional Access"
}

resource "azuread_named_location" "australia" {
  display_name = "Allowed countries - Australia"
  country {
    countries_and_regions                 = ["AU"]
    include_unknown_countries_and_regions = false
  }
}

resource "azuread_conditional_access_policy" "ca001_mfa_all" {
  display_name = "CA001 - Require MFA for all users"
  state        = var.policy_state
  conditions {
    client_app_types = ["all"]
    applications { included_applications = ["All"] }
    users {
      included_users  = ["All"]
      excluded_groups = [azuread_group.breakglass.object_id]
    }
  }
  grant_controls {
    operator          = "OR"
    built_in_controls = ["mfa"]
  }
}

resource "azuread_conditional_access_policy" "ca002_block_legacy" {
  display_name = "CA002 - Block legacy authentication"
  state        = var.policy_state
  conditions {
    client_app_types = ["exchangeActiveSync", "other"]
    applications { included_applications = ["All"] }
    users {
      included_users  = ["All"]
      excluded_groups = [azuread_group.breakglass.object_id]
    }
  }
  grant_controls {
    operator          = "OR"
    built_in_controls = ["block"]
  }
}

resource "azuread_conditional_access_policy" "ca003_admins_compliant_device" {
  display_name = "CA003 - Admins require MFA and a compliant device"
  state        = var.policy_state
  conditions {
    client_app_types = ["all"]
    applications { included_applications = ["All"] }
    users {
      included_roles  = [local.global_admin_role]
      excluded_groups = [azuread_group.breakglass.object_id]
    }
  }
  grant_controls {
    operator          = "AND"
    built_in_controls = ["mfa", "compliantDevice"]
  }
}

resource "azuread_conditional_access_policy" "ca004_block_outside_au" {
  display_name = "CA004 - Block sign-in from outside Australia"
  state        = var.policy_state
  conditions {
    client_app_types = ["all"]
    applications { included_applications = ["All"] }
    users {
      included_users  = ["All"]
      excluded_groups = [azuread_group.breakglass.object_id]
    }
    locations {
      included_locations = ["All"]
      excluded_locations = [azuread_named_location.australia.id]
    }
  }
  grant_controls {
    operator          = "OR"
    built_in_controls = ["block"]
  }
}

output "policies" {
  value = [for p in [azuread_conditional_access_policy.ca001_mfa_all, azuread_conditional_access_policy.ca002_block_legacy,
    azuread_conditional_access_policy.ca003_admins_compliant_device, azuread_conditional_access_policy.ca004_block_outside_au] : p.display_name]
}
