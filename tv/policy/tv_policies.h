// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this file,
// You can obtain one at https://mozilla.org/MPL/2.0/.

#ifndef BRAVE_TV_POLICY_TV_POLICIES_H_
#define BRAVE_TV_POLICY_TV_POLICIES_H_

namespace policy {
class PolicyMap;
}  // namespace policy

namespace tv_policy {

// Adds the fork's fixed browser-level (local state) policies to `map`.
void AddBrowserPolicies(policy::PolicyMap& map);

// Adds the fork's fixed profile-level policies to `map`.
void AddProfilePolicies(policy::PolicyMap& map);

}  // namespace tv_policy

#endif  // BRAVE_TV_POLICY_TV_POLICIES_H_
