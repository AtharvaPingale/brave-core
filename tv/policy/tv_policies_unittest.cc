// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this file,
// You can obtain one at https://mozilla.org/MPL/2.0/.

#include "brave/tv/policy/tv_policies.h"

#include "base/containers/contains.h"
#include "base/values.h"
#include "components/policy/core/common/policy_map.h"
#include "components/policy/core/common/policy_types.h"
#include "components/policy/policy_constants.h"
#include "testing/gtest/include/gtest/gtest.h"

namespace tv_policy {

TEST(TvPoliciesTest, BrowserPoliciesTurnOffReporting) {
  policy::PolicyMap map;
  AddBrowserPolicies(map);
  EXPECT_EQ(base::Value(false),
            *map.GetValue(policy::key::kBraveP3AEnabled,
                          base::Value::Type::BOOLEAN));
  EXPECT_EQ(base::Value(false),
            *map.GetValue(policy::key::kBraveStatsPingEnabled,
                          base::Value::Type::BOOLEAN));
  EXPECT_EQ(base::Value(false),
            *map.GetValue(policy::key::kMetricsReportingEnabled,
                          base::Value::Type::BOOLEAN));
  EXPECT_EQ(base::Value(2), *map.GetValue(policy::key::kChromeVariations,
                                          base::Value::Type::INTEGER));
}

TEST(TvPoliciesTest, ProfilePoliciesDisableServices) {
  policy::PolicyMap map;
  AddProfilePolicies(map);
  for (const char* key :
       {policy::key::kBraveRewardsDisabled, policy::key::kBraveWalletDisabled,
        policy::key::kBraveVPNDisabled, policy::key::kBraveNewsDisabled,
        policy::key::kBraveTalkDisabled, policy::key::kSyncDisabled}) {
    EXPECT_EQ(base::Value(true),
              *map.GetValue(key, base::Value::Type::BOOLEAN))
        << key;
  }
  for (const char* key : {policy::key::kBraveAIChatEnabled,
                          policy::key::kBraveWebDiscoveryEnabled}) {
    EXPECT_EQ(base::Value(false),
              *map.GetValue(key, base::Value::Type::BOOLEAN))
        << key;
  }
}

TEST(TvPoliciesTest, SyncDisabledIsAllowedAsExperimental) {
  policy::PolicyMap map;
  AddProfilePolicies(map);
  const base::Value* list = map.GetValue(
      policy::key::kEnableExperimentalPolicies, base::Value::Type::LIST);
  ASSERT_TRUE(list);
  EXPECT_TRUE(base::Contains(list->GetList(),
                             base::Value(policy::key::kSyncDisabled)));
}

TEST(TvPoliciesTest, PoliciesUseBraveSource) {
  policy::PolicyMap map;
  AddBrowserPolicies(map);
  AddProfilePolicies(map);
  for (const auto& [key, entry] : map) {
    EXPECT_EQ(policy::POLICY_SOURCE_BRAVE, entry.source) << key;
    EXPECT_EQ(policy::POLICY_LEVEL_MANDATORY, entry.level) << key;
  }
}

}  // namespace tv_policy
