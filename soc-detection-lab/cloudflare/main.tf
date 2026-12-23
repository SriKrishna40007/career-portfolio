# Cloudflare free-plan protection for the lab's public test site.
# terraform init && terraform plan -var zone_id=... (token needs Zone WAF:Edit and Zone Settings:Edit)
terraform {
  required_providers {
    cloudflare = { source = "cloudflare/cloudflare", version = "~> 4.40" }
  }
}

variable "zone_id" { type = string }
variable "allowed_country" {
  type    = string
  default = "AU"
}

provider "cloudflare" {} # reads CLOUDFLARE_API_TOKEN from the environment

resource "cloudflare_ruleset" "waf_custom" {
  zone_id     = var.zone_id
  name        = "soclab custom WAF rules"
  description = "Block common attack paths and non-AU admin access"
  kind        = "zone"
  phase       = "http_request_firewall_custom"

  rules {
    action      = "block"
    description = "Block probes for secrets and admin panels"
    expression  = "(http.request.uri.path contains \"/.env\") or (http.request.uri.path contains \"/wp-login.php\") or (http.request.uri.path contains \"/.git/\")"
    enabled     = true
  }
  rules {
    action      = "managed_challenge"
    description = "Challenge admin area from outside Australia"
    expression  = "(starts_with(http.request.uri.path, \"/admin\") and ip.geoip.country ne \"${var.allowed_country}\")"
    enabled     = true
  }
  rules {
    action      = "block"
    description = "Block known bad user agents"
    expression  = "(lower(http.user_agent) contains \"sqlmap\") or (lower(http.user_agent) contains \"nikto\")"
    enabled     = true
  }
}

resource "cloudflare_ruleset" "rate_limit" {
  zone_id = var.zone_id
  name    = "soclab rate limiting"
  kind    = "zone"
  phase   = "http_ratelimit"

  rules {
    action      = "block"
    description = "Throttle login brute force"
    expression  = "(http.request.uri.path eq \"/login\")"
    enabled     = true
    ratelimit {
      characteristics     = ["cf.colo.id", "ip.src"]
      period              = 10
      requests_per_period = 5
      mitigation_timeout  = 10
    }
  }
}
