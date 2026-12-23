<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { FFmpeg } from '@ffmpeg/ffmpeg';
	import { fetchFile } from '@ffmpeg/util';
	// Der Umwandler liegt im Projekt, es gibt keinen Abruf bei Drittanbietern
	import core_url from '@ffmpeg/core?url';
	import wasm_url from '@ffmpeg/core/wasm?url';
	import { footerVisible, navbarVisible } from '$lib/stores.svelte';
	import { getLocalization } from '$lib/i18n';
	import { onDestroy } from 'svelte';

	const { t } = getLocalization();
	navbarVisible.visible = false;
	footerVisible.visible = false;
	onDestroy(() => {
		navbarVisible.visible = true;
		footerVisible.visible = true;
	});

	type Status = 'idle' | 'compressing' | 'uploading' | 'done';
	let status: Status = $state('idle');
	let files: FileList | undefined = $state();
	let progress = $state(0);
	let error = $state('');

	const compress = async (file: File): Promise<Blob> => {
		const ffmpeg = new FFmpeg();
		ffmpeg.on('progress', (p) => (progress = Math.min(1, Math.max(0, p.progress))));
		try {
			await ffmpeg.load({ coreURL: core_url, wasmURL: wasm_url });
			await ffmpeg.writeFile('input', await fetchFile(file));
			const exit_code = await ffmpeg.exec([
				'-i', 'input',
				'-vcodec', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p',
				// höchstens 1080 Pixel breit, kleine Videos werden nicht vergrößert
				'-vf', 'scale=trunc(min(1080\\,iw)/2)*2:-2',
				'-movflags', '+faststart',
				'out.mp4'
			]);
			if (exit_code !== 0) throw new Error('ffmpeg failed');
			return new Blob([await ffmpeg.readFile('out.mp4')], { type: 'video/mp4' });
		} finally {
			ffmpeg.terminate();
		}
	};

	const upload = (video: Blob) =>
		new Promise<string>((resolve, reject) => {
			// fetch kennt keinen Fortschritt beim Hochladen
			const xhr = new XMLHttpRequest();
			xhr.upload.onprogress = (e) => {
				if (e.lengthComputable) progress = e.loaded / e.total;
			};
			xhr.onload = () =>
				xhr.status === 200
					? resolve(JSON.parse(xhr.responseText).id)
					: reject(new Error(String(xhr.status)));
			xhr.onerror = () => reject(new Error('network'));
			xhr.open('POST', '/api/v1/storage/raw');
			xhr.setRequestHeader('Content-Type', 'video/mp4');
			xhr.send(video);
		});

	const submit = async (e: Event) => {
		e.preventDefault();
		const file = files?.[0];
		if (!file || status === 'compressing' || status === 'uploading') return;
		error = '';
		progress = 0;
		try {
			status = 'compressing';
			const video = await compress(file);
			progress = 0;
			status = 'uploading';
			const id = await upload(video);
			status = 'done';
			// Der Editor im anderen Fenster übernimmt das Video
			localStorage.setItem('video_upload_id', id);
			window.close();
		} catch (err) {
			console.error(err);
			error =
				err.message === '409'
					? $t('design.storage_full')
					: status === 'compressing'
						? $t('design.video_unreadable')
						: $t('design.upload_failed');
			status = 'idle';
		}
	};

	const confirm_leave = (e: BeforeUnloadEvent) => {
		if (status === 'compressing' || status === 'uploading') e.preventDefault();
	};
</script>

<svelte:window onbeforeunload={confirm_leave} />
<svelte:head>
	<title>ClassQuiz - {$t('uploader.upload_a_video')}</title>
</svelte:head>

<form class="page page-narrow my-auto flex flex-col gap-6" onsubmit={submit}>
	<div>
		<h1 class="page-title">{$t('uploader.upload_a_video')}</h1>
		<p class="text-secondary mt-2">{$t('design.video_hint')}</p>
	</div>

	{#if status === 'done'}
		<div class="card flex flex-col items-start gap-4">
			<p class="text-success text-lg font-bold" role="status">✓ {$t('design.video_done')}</p>
			<a href="/edit/files" class="btn btn-primary">{$t('words.files_library')}</a>
		</div>
	{:else}
		<input
			type="file"
			bind:files
			class="input"
			aria-label={$t('words.video')}
			accept="video/*"
			disabled={status !== 'idle'}
		/>
		{#if error}<p class="text-danger font-semibold" role="alert">{error}</p>{/if}
		{#if status === 'idle'}
			<button type="submit" class="btn btn-primary btn-lg self-start" disabled={!files?.length}>
				{$t('uploader.upload_video')}
			</button>
		{:else}
			<div class="flex flex-col gap-2.5">
				<div class="flex justify-between gap-4 font-semibold">
					<span role="status"
						>{status === 'compressing' ? $t('design.video_converting') : $t('design.video_uploading')}</span
					>
					<span class="tabular-nums">{Math.round(progress * 100)} %</span>
				</div>
				<div class="bg-surface-2 h-3 overflow-hidden rounded-full">
					<div class="bg-primary h-full rounded-full transition-[width]" style="width: {progress * 100}%"></div>
				</div>
			</div>
		{/if}
	{/if}
</form>
