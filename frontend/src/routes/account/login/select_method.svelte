<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
	let { session_data = {}, step, selected_method = $bindable() } = $props();

	const set_available_methods = (step_var: number): string => {
		if (step_var === 1) {
			return session_data.step_1;
		} else if (step_var === 2) {
			return session_data.step_2;
		}
	};
	let available_methods = $derived(set_available_methods(step));

	const methods = [
		{ key: 'PASSWORD', name: $t('words.password'), text: $t('design.m_password') },
		{ key: 'PASSKEY', name: 'Passkey', text: $t('design.m_passkey') },
		{ key: 'TOTP', name: $t('words.totp'), text: $t('design.m_totp') }
	];
</script>

<div class="flex flex-col gap-3">
	{#each methods.filter((m) => available_methods.includes(m.key)) as method}
		<button
			type="button"
			class="border-field hover:bg-surface-2 rounded-xl border px-4 py-3 text-left transition"
			onclick={() => (selected_method = method.key)}
		>
			<span class="block text-lg font-bold">{method.name}</span>
			<span class="text-secondary block">{method.text}</span>
		</button>
	{/each}
</div>
