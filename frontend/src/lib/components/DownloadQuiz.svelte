<script lang="ts">
	import { onMount } from 'svelte';
	import { fade } from 'svelte/transition';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	interface Props {
		quiz_id?: string | null;
	}

	let { quiz_id = $bindable(null) }: Props = $props();

	const close = () => {
		quiz_id = null;
	};

	const onKeydown = (e: KeyboardEvent) => {
		if (e.key === 'Escape') close();
	};

	onMount(() => {
		window.addEventListener('keydown', onKeydown);
		return () => window.removeEventListener('keydown', onKeydown);
	});
</script>

{#if quiz_id}
	<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
	<div class="modal-backdrop" onclick={(e) => e.target === e.currentTarget && close()} transition:fade={{ duration: 100 }}>
		<div class="modal flex flex-col gap-5" role="dialog" aria-modal="true">
			<div class="flex items-center justify-between gap-4">
				<h1 class="section-title">{$t('downloader.select_download_type')}</h1>
				<button type="button" onclick={close} class="icon-btn -mr-2" aria-label={$t('words.close')}>
				<svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg>
			</button>
			</div>
			<div class="grid gap-3 sm:grid-cols-2">
				<a class="btn btn-primary" href={`/api/v1/eximport/${quiz_id}`}>
					{$t('downloader.own_format')}
				</a>
				<a class="btn btn-secondary" href={`/api/v1/eximport/excel/${quiz_id}`}>
					{$t('downloader.excel_format')}
				</a>
			</div>
			<p class="text-secondary">{$t('downloader.help')}</p>
		</div>
	</div>
{/if}
