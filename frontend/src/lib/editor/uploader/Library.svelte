<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { PrivateImageData } from '$lib/quiz_types';
	import Spinner from '$lib/Spinner.svelte';
	import type { EditorData } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';

	interface Props {
		data: EditorData;
		selected_question: number;
		modalOpen: boolean;
	}

	let { data = $bindable(), selected_question, modalOpen = $bindable() }: Props = $props();

	const { t } = getLocalization();

	const fetch_images = async (): Promise<PrivateImageData> => {
		const response = await fetch('/api/v1/storage/list/last?count=50');
		return await response.json();
	};
	let image_fetch = fetch_images();

	const set_image = (id: string) => {
		if (selected_question === undefined) {
			data.cover_image = id;
		} else if (selected_question === -1) {
			data.background_image = id;
		} else {
			data.questions[selected_question].image = id;
		}
		modalOpen = false;
	};
</script>

{#await image_fetch}
	<Spinner />
{:then images}
	<div class="grid grid-cols-2 gap-3 overflow-y-auto p-1 sm:grid-cols-3 lg:grid-cols-4">
		{#each images as image}
			<button
				type="button"
				class="border-base hover:bg-surface-2 flex flex-col overflow-hidden rounded-xl border text-left transition"
				onclick={() => set_image(image.id)}
			>
				{#if image.mime_type?.startsWith('video/')}
					<video src="/api/v1/storage/download/{image.id}" preload="metadata" muted class="bg-surface-2 h-32 w-full object-cover"></video>
				{:else}
					<img src="/api/v1/storage/download/{image.id}" loading="lazy" alt={image.alt_text ?? ''} class="bg-surface-2 h-32 w-full object-cover" />
				{/if}
				<span class="truncate px-3 py-2 text-[0.9375rem] font-semibold">{image.filename ?? image.alt_text ?? $t(image.mime_type?.startsWith('video/') ? 'words.video' : 'words.image')}</span>
			</button>
		{:else}
			<p class="text-secondary col-span-full py-8 text-center">{$t('design.library_empty')}</p>
		{/each}
	</div>
{/await}
