// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

import { redirect } from '@sveltejs/kit';

// Die Dateien liegen inzwischen in der Medienbibliothek
export const load = () => redirect(307, '/edit/files');
