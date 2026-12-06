import { defineCollection } from 'astro:content';
import { docsLoader, i18nLoader } from '@astrojs/starlight/loaders';
import { docsSchema, i18nSchema } from '@astrojs/starlight/schema';
import { z } from 'astro/zod';

export const collections = {
  docs: defineCollection({ loader: docsLoader(), schema: docsSchema() }),
  // UI strings of our own components (Footer.astro, OpenMapsurvey.astro) per locale, in
  // src/content/i18n/<code>.json; Starlight's built-in strings ship with the theme. A new
  // `ms.*` key is declared here and added to EVERY file there (see help/CONTRIBUTING.md).
  i18n: defineCollection({
    loader: i18nLoader(),
    schema: i18nSchema({
      extend: z.object({
        'ms.openApp': z.string().optional(),
        'ms.feedback.question': z.string().optional(),
        'ms.feedback.yes': z.string().optional(),
        'ms.feedback.no': z.string().optional(),
        'ms.feedback.notePlaceholder': z.string().optional(),
        'ms.feedback.noteLabel': z.string().optional(),
        'ms.feedback.send': z.string().optional(),
        'ms.feedback.thanks': z.string().optional(),
        'ms.stuck.question': z.string().optional(),
        'ms.stuck.link': z.string().optional(),
        'ms.stuck.rest': z.string().optional(),
      }),
    }),
  }),
};
