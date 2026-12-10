// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this file,
// You can obtain one at https://mozilla.org/MPL/2.0/.

#include "brave/tv/policy/tv_policies.h"

#include <utility>

#include "base/values.h"
#include "components/policy/core/common/policy_map.h"
#include "components/policy/core/common/policy_types.h"
#include "components/policy/policy_constants.h"

namespace tv_policy {

namespace {

// Same level, scope and source as Brave Origin's policies. The Brave source
// keeps Chromium's "managed by your organization" UI hidden.
void Set(policy::PolicyMap& map, const char* key, base::Value value) {
  map.Set(key, policy::POLICY_LEVEL_MANDATORY, policy::POLICY_SCOPE_USER,
          policy::POLICY_SOURCE_BRAVE, std::move(value), nullptr);
}

}  // namespace

void AddBrowserPolicies(policy::PolicyMap& map) {
  Set(map, policy::key::kBraveP3AEnabled, base::Value(false));
  Set(map, policy::key::kBraveStatsPingEnabled, base::Value(false));
  // Usage statistics and crash reports.
  Set(map, policy::key::kMetricsReportingEnabled, base::Value(false));
  // 2 = no variations (no field trials from the seed server).
  Set(map, policy::key::kChromeVariations, base::Value(2));
}

void AddProfilePolicies(policy::PolicyMap& map) {
  Set(map, policy::key::kBraveRewardsDisabled, base::Value(true));
  Set(map, policy::key::kBraveWalletDisabled, base::Value(true));
  Set(map, policy::key::kBraveVPNDisabled, base::Value(true));
  Set(map, policy::key::kBraveAIChatEnabled, base::Value(false));
  Set(map, policy::key::kBraveNewsDisabled, base::Value(true));
  Set(map, policy::key::kBraveTalkDisabled, base::Value(true));
  Set(map, policy::key::kBraveWebDiscoveryEnabled, base::Value(false));
  Set(map, policy::key::kSyncDisabled, base::Value(true));
  // SyncDisabled is "future_on" Android, so stable and beta channels drop it
  // unless it is listed here.
  base::ListValue experimental;
  experimental.Append(policy::key::kSyncDisabled);
  Set(map, policy::key::kEnableExperimentalPolicies,
      base::Value(std::move(experimental)));
}

}  // namespace tv_policy
