// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

import i18next from 'i18next';
import en from './locales/en.json';
import de from './locales/de.json';
import fr from './locales/fr.json';
import tr from './locales/tr.json';
import id from './locales/id.json';
import ca from './locales/ca.json';
import it from './locales/it.json';
import es from './locales/es.json';
import nb_no from './locales/nb_NO.json';
import zh_Hant from './locales/zh_Hant.json';
import pl from './locales/pl.json';
import pt from './locales/pt.json';
import uk from './locales/uk.json';
import nl from './locales/nl.json';
import hu from './locales/hu.json';
import vi from './locales/vi.json';
import ta from './locales/ta.json';
import pt_BR from './locales/pt_BR.json';
import ja from './locales/ja.json';
import LanguageDetector from 'i18next-browser-languagedetector';

import type { i18n } from 'i18next';

/**
 * Die Sprachdateien nutzen noch die alten "_plural"-Schlüssel, die i18next nicht mehr kennt.
 * Hier werden daraus die aktuellen Pluralformen erzeugt, ohne die Dateien (Weblate) zu ändern.
 */
const with_plurals = (node: Record<string, any>): Record<string, any> => {
	const result: Record<string, any> = {};
	for (const [key, value] of Object.entries(node)) {
		if (value !== null && typeof value === 'object' && !Array.isArray(value)) {
			result[key] = with_plurals(value);
			continue;
		}
		result[key] = value;
		if (key.endsWith('_plural') && value) {
			const base = key.slice(0, -'_plural'.length);
			for (const form of ['few', 'many', 'other']) {
				result[`${base}_${form}`] ??= value;
			}
		}
	}
	return result;
};

export class I18nService {
	i18n: i18n;

	constructor() {
		this.i18n = i18next;
		this.initialize();
	}
	t(key: string, replacements?: Record<string, unknown>): string {
		return this.i18n.t(key, replacements);
	}

	// Initializing i18n
	initialize(): void {
		this.i18n.use(LanguageDetector).init({
			// lng: INITIAL_LANGUAGE,
			compatibilityJSON: 'v4',
			fallbackLng: 'en',
			debug: false,
			defaultNS: 'translation',
			interpolation: {
				escapeValue: false
			},
			returnEmptyString: false,
			simplifyPluralSuffix: true,
			detection: {
				order: ['querystring', 'cookie', 'localStorage', 'navigator'],
				lookupQuerystring: 'lng',
				lookupLocalStorage: 'language',
				lookupSessionStorage: true
			}
		});
		this.i18n.addResourceBundle('en', 'translation', with_plurals(en));
		this.i18n.addResourceBundle('de', 'translation', with_plurals(de));
		this.i18n.addResourceBundle('fr', 'translation', with_plurals(fr));
		this.i18n.addResourceBundle('tr', 'translation', with_plurals(tr));
		this.i18n.addResourceBundle('id', 'translation', with_plurals(id));
		this.i18n.addResourceBundle('it', 'translation', with_plurals(it));
		this.i18n.addResourceBundle('ca', 'translation', with_plurals(ca));
		this.i18n.addResourceBundle('es', 'translation', with_plurals(es));
		this.i18n.addResourceBundle('nb_NO', 'translation', with_plurals(nb_no));
		this.i18n.addResourceBundle('zh_Hant', 'translation', with_plurals(zh_Hant));
		this.i18n.addResourceBundle('zh_Hant', 'translation', with_plurals(zh_Hant));
		this.i18n.addResourceBundle('pl', 'translation', with_plurals(pl));
		this.i18n.addResourceBundle('pt', 'translation', with_plurals(pt));
		this.i18n.addResourceBundle('uk', 'translation', with_plurals(uk));
		this.i18n.addResourceBundle('nl', 'translation', with_plurals(nl));
		this.i18n.addResourceBundle('hu', 'translation', with_plurals(hu));
		this.i18n.addResourceBundle('vi', 'translation', with_plurals(vi));
		this.i18n.addResourceBundle('ta', 'translation', with_plurals(ta));
		this.i18n.addResourceBundle('pt_BR', 'translation', with_plurals(pt_BR));
		this.i18n.addResourceBundle('ja', 'translation', with_plurals(ja));
	}

	changeLanguage(language: string): void {
		this.i18n.changeLanguage(language);
	}
}
