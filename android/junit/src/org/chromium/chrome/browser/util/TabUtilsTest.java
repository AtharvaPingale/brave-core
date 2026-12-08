/* Copyright (c) 2026 The Brave Authors. All rights reserved.
 * This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this file,
 * You can obtain one at https://mozilla.org/MPL/2.0/. */

package org.chromium.chrome.browser.util;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertSame;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.ArgumentMatchers.isNull;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import org.junit.After;
import org.junit.Before;
import org.junit.Rule;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.MockitoJUnit;
import org.mockito.junit.MockitoRule;

import org.chromium.base.ActivityState;
import org.chromium.base.ApplicationStatus;
import org.chromium.base.test.BaseRobolectricTestRunner;
import org.chromium.chrome.browser.app.BraveActivity;
import org.chromium.chrome.browser.tab.Tab;
import org.chromium.chrome.browser.tab.TabLaunchType;
import org.chromium.chrome.browser.tabmodel.TabCreator;
import org.chromium.content_public.browser.LoadUrlParams;
import org.chromium.url.Origin;

/**
 * Tests that {@link TabUtils} opens URLs from web content (e.g. Brave News feed items) as
 * cross-site links, so they don't get SameSite=Strict cookies or {@code Sec-Fetch-Site: none}.
 */
@RunWith(BaseRobolectricTestRunner.class)
public class TabUtilsTest {
    private static final String URL = "https://b.com/";

    @Rule public MockitoRule mMockitoRule = MockitoJUnit.rule();

    @Mock private BraveActivity mBraveActivity;
    @Mock private Tab mActivityTab;
    @Mock private TabCreator mTabCreator;
    @Mock private Origin mOpaqueOrigin;

    @Before
    public void setUp() {
        Origin.setOpaqueOriginFactoryForTesting(() -> mOpaqueOrigin);
        when(mBraveActivity.getActivityTab()).thenReturn(mActivityTab);
        when(mBraveActivity.getTabCreator(true)).thenReturn(mTabCreator);
        // Makes `mBraveActivity` what `BraveActivity.getBraveActivity()` returns.
        ApplicationStatus.onStateChangeForTesting(mBraveActivity, ActivityState.CREATED);
    }

    @After
    public void tearDown() {
        ApplicationStatus.onStateChangeForTesting(mBraveActivity, ActivityState.DESTROYED);
        Origin.setOpaqueOriginFactoryForTesting(null);
    }

    // Browser-initiated, so the load shows in the omnibox and doesn't launch apps.
    private static void assertBrowserInitiatedLoadOfUrl(LoadUrlParams params) {
        assertEquals(URL, params.getUrl());
        assertFalse(params.getIsRendererInitiated());
    }

    @Test
    public void openUntrustedUrlInSameTab_usesOpaqueInitiator() {
        TabUtils.openUntrustedUrlInSameTab(URL);

        ArgumentCaptor<LoadUrlParams> params = ArgumentCaptor.forClass(LoadUrlParams.class);
        verify(mActivityTab).loadUrl(params.capture());
        assertBrowserInitiatedLoadOfUrl(params.getValue());
        assertSame(mOpaqueOrigin, params.getValue().getInitiatorOrigin());
    }

    @Test
    public void openUntrustedUrlInNewTab_usesOpaqueInitiator() {
        TabUtils.openUntrustedUrlInNewTab(/* isIncognito= */ true, URL);

        ArgumentCaptor<LoadUrlParams> params = ArgumentCaptor.forClass(LoadUrlParams.class);
        verify(mTabCreator)
                .createNewTab(params.capture(), eq(TabLaunchType.FROM_CHROME_UI), isNull());
        assertBrowserInitiatedLoadOfUrl(params.getValue());
        assertSame(mOpaqueOrigin, params.getValue().getInitiatorOrigin());
    }

    // Control: Brave's own URLs still open without an initiator.
    @Test
    public void openUrlInSameTab_hasNoInitiator() {
        TabUtils.openUrlInSameTab(URL);

        ArgumentCaptor<LoadUrlParams> params = ArgumentCaptor.forClass(LoadUrlParams.class);
        verify(mActivityTab).loadUrl(params.capture());
        assertBrowserInitiatedLoadOfUrl(params.getValue());
        assertNull(params.getValue().getInitiatorOrigin());
    }
}
