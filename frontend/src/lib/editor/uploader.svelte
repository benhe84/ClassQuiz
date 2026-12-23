<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { Dashboard as SvelteDashboard } from '@uppy/svelte';
	import Uppy from '@uppy/core';
	import German from '@uppy/locales/lib/de_DE.js';
	import XHRUpload from '@uppy/xhr-upload';
	import ImageEditor from '@uppy/image-editor';
	import Compressor from '@uppy/compressor';
	import { fade } from 'svelte/transition';

	// CSS imports
	import '@uppy/core/dist/style.css';
	import '@uppy/dashboard/dist/style.css';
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
	let video_popup: undefined | WindowProxy = $state.raw(undefined);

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

	const uppy = new Uppy({
		locale: $t('design.uppy_locale') === 'de' ? German : undefined,
		restrictions: {
			maxFileSize: 10_490_000,
			maxNumberOfFiles: 1,
			allowedFileTypes: ['image/png', 'image/jpeg', 'image/gif', 'image/webp']
		}
	})
		.use(ImageEditor, { quality: 0.8 })
		.use(Compressor, {
			quality: 0.6
		})
		.use(XHRUpload, {
			endpoint: `/api/v1/storage/`
		});
	const dashboard_props = {
		width: '100%',
		height: 420,
		proudlyDisplayPoweredByUppy: false,
		theme: document.documentElement.classList.contains('dark') ? 'dark' : 'light'
	} as const;

	const set_media = (id: string) => {
		if (selected_question === undefined) {
			data.cover_image = id;
		} else if (selected_question === -1) {
			data.background_image = id;
		} else {
			data.questions[selected_question].image = id;
		}
		modalOpen = false;
		selected_type = null;
	};

	uppy.on('complete', (result) => {
		// Bei einem Fehler bleibt das Fenster offen, dort lässt sich der Upload wiederholen
		const id = result.successful?.[0]?.response?.body?.id;
		if (id) set_media(String(id));
	});

	onMount(() => {
		const on_storage = (e: StorageEvent) => {
			// Nur das Feld reagiert, das das Videofenster geöffnet hat
			if (e.key !== 'video_upload_id' || !e.newValue || !video_popup) return;
			localStorage.removeItem('video_upload_id');
			video_popup = undefined;
			set_media(e.newValue);
		};
		const on_keydown = (e: KeyboardEvent) => {
			if (e.key === 'Escape') {
				modalOpen = false;
				selected_type = null;
			}
		};
		window.addEventListener('storage', on_storage);
		window.addEventListener('keydown', on_keydown);
		return () => {
			window.removeEventListener('storage', on_storage);
			window.removeEventListener('keydown', on_keydown);
			uppy.destroy();
		};
	});

	const upload_video = () => {
		const popup = window.open('/edit/videos', '_blank', 'popup=true,width=720,height=640');
		if (!popup) return;
		video_popup = popup;
		// Schließt jemand das Fenster vorzeitig, soll der Knopf wieder erscheinen
		const timer = setInterval(() => {
			if (!popup.closed) return;
			clearInterval(timer);
			setTimeout(() => {
				if (video_popup === popup) video_popup = undefined;
			}, 1000);
		}, 500);
	};

	const handle_on_click = (e: Event) => {
		if (e.target === e.currentTarget) {
			modalOpen = false;
			selected_type = null;
		}
	};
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
					{#if selected_type === AvailableUploadTypes.Image}
						{$t('design.upload_image')}
					{:else if selected_type === AvailableUploadTypes.Video}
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
				<SvelteDashboard {uppy} props={dashboard_props} plugins={['ImageEditor']} />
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

<style>
	:global(.uppy-Root .uppy-c-btn-primary) {
		min-height: 2.75rem;
		border-radius: 0.75rem;
		background-color: var(--primary) !important;
		font-weight: 700;
	}
	:global(.uppy-Root) {
		font-family: var(--font-sans);
	}
</style>
