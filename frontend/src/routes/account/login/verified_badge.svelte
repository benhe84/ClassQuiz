<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
</script>

<p
	class="text-success mb-5 rounded-xl bg-[color-mix(in_srgb,var(--success)_12%,transparent)] px-4 py-3 font-semibold"
	role="alert"
>
	{$t('design.verified')}
</p>
