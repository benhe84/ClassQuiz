<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { Dashboard as SvelteDashboard } from '@uppy/svelte';
	import Uppy from '@uppy/core';
	import DropTarget from '@uppy/drop-target';
	import XHRUpload from '@uppy/xhr-upload';
	import ImageEditor from '@uppy/image-editor';
	import Dashboard from '@uppy/dashboard';
	import Compressor from '@uppy/compressor';
	import { fade } from 'svelte/transition';

	// CSS imports
	import '@uppy/core/dist/style.css';
	import '@uppy/dashboard/dist/style.css';
	import '@uppy/drop-target/dist/style.css';
	import '@uppy/image-editor/dist/style.css';
	import type { EditorData } from '../quiz_types';
	import { getLocalization } from '$lib/i18n';
	import { onMount } from 'svelte';
	import Library from '$lib/editor/uploader/Library.svelte';
	import Pixabay from '$lib/editor/uploader/Pixabay.svelte';

	const { t } = getLocalization();
	let {
		modalOpen = $bindable(),
		data,
		selected_question,
		video_upload = false,
		library_enabled = true
	}: {
		modalOpen: boolean;
		data: EditorData;
		selected_question?: number;
		video_upload: boolean;
		library_enabled?: boolean;
	} = $props();

	// eslint-disable-next-line no-undef
	let video_popup: undefined | WindowProxy = $state(undefined);

	let selected_type: AvailableUploadTypes | null = $state(null);

	// eslint-disable-next-line no-unused-vars
	enum AvailableUploadTypes {
		// eslint-disable-next-line no-unused-vars
		Image,
		// eslint-disable-next-line no-unused-vars
		Video,
		// eslint-disable-next-line no-unused-vars
		Library,
		// eslint-disable-next-line no-unused-vars
		Pixabay
	}

	const uppy = new Uppy()
		.use(DropTarget, {
			target: document.body
		})
		.use(Dashboard)
		.use(ImageEditor, {
			target: Dashboard,
			quality: 0.8
		})
		.use(Compressor, {
			quality: 0.6
		})
		.use(XHRUpload, {
			endpoint: `/api/v1/storage/`
		});
	const properties = {
		inline: true,
		restrictions: {
			maxFileSize: 10_490_000,
			maxNumberOfFiles: 1,
			allowedFileTypes: ['image/*']
			// allowedFileTypes: ['.gif', '.jpg', '.jpeg', '.png', '.svg', '.webp']
		}
	};
	let image_id: string;
	uppy.on('upload-success', (file, response) => {
		image_id = response.body.id;
	});
	uppy.on('complete', (_) => {
		if (selected_question === undefined) {
			data.cover_image = image_id;
		} else if (selected_question === -1) {
			data.background_image = image_id;
		} else {
			data.questions[selected_question].image = image_id;
		}

		modalOpen = false;
		selected_type = null;
	});

	onMount(() => {
		window.addEventListener('storage', (e) => {
			if (e.key !== 'video_upload_id') {
				return;
			}
			localStorage.removeItem('video_upload_id');
			data.questions[selected_question].image = e.newValue;
			selected_type = null;
		});
	});

	const upload_video = async () => {
		video_popup = window.open(
			'/edit/videos',
			'_blank',
			'popup=true,toolbar=false,menubar=false,location=false,'
		);
		video_popup.addEventListener('beforeunload', () => {
			video_popup = undefined;
		});
	};

	const handle_on_click = (e: Event) => {
		if (e.target === e.currentTarget) {
			modalOpen = false;
			selected_type = null;
		}
	};
	onMount(() => {
		window.addEventListener('keydown', (e: KeyboardEvent) => {
			if (e.key === 'Escape') {
				modalOpen = false;
				selected_type = null;
			}
		});
	});
</script>

{#if modalOpen}
	<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
	<div class="modal-backdrop" onclick={handle_on_click} transition:fade={{ duration: 100 }}>
		<div
			class="modal flex max-h-full flex-col gap-5 {selected_type === AvailableUploadTypes.Image
				? 'max-w-[50rem]'
				: selected_type === AvailableUploadTypes.Library ||
					  selected_type === AvailableUploadTypes.Pixabay
					? 'max-w-4xl'
					: ''}"
			role="dialog"
			aria-modal="true"
		>
			<div class="flex items-center justify-between gap-4">
				<h1 class="text-2xl font-bold">
					{#if selected_type === AvailableUploadTypes.Video}
						{$t('uploader.upload_a_video')}
					{:else if selected_type === AvailableUploadTypes.Library}
						{$t('words.library')}
					{:else if selected_type === AvailableUploadTypes.Pixabay}
						{$t('uploader.images_by_pixabay')}
					{:else}
						{$t('uploader.select_upload_type')}
					{/if}
				</h1>
				<button type="button" onclick={() => {
						modalOpen = false;
						selected_type = null;
					}} class="icon-btn -mr-2" aria-label={$t('words.close')}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg></button>
			</div>
			{#if selected_type === null}
				<div class="grid gap-3 sm:grid-cols-2">
					<button type="button" class="btn btn-primary btn-lg" onclick={() => (selected_type = AvailableUploadTypes.Image)}>
						{$t('words.image')}
					</button>
					{#if video_upload}
						<button type="button" class="btn btn-secondary btn-lg" onclick={() => (selected_type = AvailableUploadTypes.Video)}>
							{$t('words.video')}
						</button>
					{/if}
					{#if library_enabled}
						<button type="button" class="btn btn-secondary btn-lg" onclick={() => (selected_type = AvailableUploadTypes.Library)}>
							{$t('words.library')}
						</button>
					{/if}
					<button type="button" class="btn btn-secondary btn-lg" onclick={() => (selected_type = AvailableUploadTypes.Pixabay)}>
						Pixabay
					</button>
				</div>
			{:else if selected_type === AvailableUploadTypes.Image}
				<SvelteDashboard {uppy} width="100%" {properties} />
			{:else if selected_type === AvailableUploadTypes.Video}
				{#if video_popup}
					<p>{$t('uploader.upload_video_popup_notice')}</p>
				{:else}
					<button type="button" class="btn btn-primary btn-lg" onclick={upload_video}>
						{$t('uploader.upload_video')}
					</button>
				{/if}
			{:else if selected_type === AvailableUploadTypes.Library}
				<Library {data} {selected_question} bind:modalOpen />
			{:else if selected_type === AvailableUploadTypes.Pixabay}
				<Pixabay {data} {selected_question} bind:modalOpen />
			{/if}
		</div>
	</div>
{/if}

<button
	class="border-field text-secondary hover:bg-surface-2 flex min-h-24 w-full items-center justify-center gap-2.5 rounded-2xl border-2 border-dashed px-4 font-semibold transition"
	type="button"
	onclick={() => {
		modalOpen = true;
	}}
>
	<svg class="h-6 w-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true">
		<path d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
	</svg>
	{$t('uploader.add_image')}
</button>
