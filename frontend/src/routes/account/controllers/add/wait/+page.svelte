<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import type { PageData } from './$types';
	import CodeDisplay from '$lib/components/controller/code.svelte';
	import Spinner from '$lib/Spinner.svelte';
	import { onMount } from 'svelte';

	const { t } = getLocalization();

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();
	let controller_seen = $state(false);
	let check_tick = $state(0);
	let interval;

	const check_if_controller_was_seen = async () => {
		const res = await fetch(`/api/v1/box-controller/web/controller?id=${data.id}`);
		const json = await res.json();
		controller_seen = Boolean(json.first_seen);
		if (controller_seen) {
			clearInterval(interval);
		}
	};

	onMount(async () => {
		await check_if_controller_was_seen();
		interval = setInterval(async () => {
			check_tick += 1;
			if (check_tick === 5) {
				await check_if_controller_was_seen();
				check_tick = 0;
			}
		}, 1000);
	});
</script>

<div class="page page-narrow empty my-auto">
	{#if controller_seen}
		<h1 class="page-title">{$t('design.ctrl_ok')}</h1>
		<a href="/account/controllers" class="btn btn-primary btn-lg">{$t('words.finish')}</a>
	{:else}
		<h1 class="page-title">{$t('design.ctrl_code')}</h1>
		<CodeDisplay code={data.code} />
		<Spinner my_20={false} />
		<p>{$t('design.ctrl_wait')}</p>
	{/if}
</div>
