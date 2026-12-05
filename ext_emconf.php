<?php

/*
 * SPDX-License-Identifier: GPL-2.0-or-later
 * SPDX-FileCopyrightText: Lufox Digital GmbH
 */

$EM_CONF[$_EXTKEY] = [
    'title' => 'AI Chat',
    'description' => 'AI chat assistant for the TYPO3 backend, using nr-llm and an MCP server for tool calling.',
    'category' => 'module',
    'version' => '0.40.0',
    'state' => 'alpha',
    'author' => 'Lufox Digital GmbH',
    'author_email' => 'typo3@lufox.de',
    'author_company' => 'Lufox Digital GmbH',
    'constraints' => [
        'depends' => [
            'php' => '8.2.0-8.99.99',
            'typo3' => '13.4.0-14.3.99',
            'filelist' => '13.4.0-14.3.99',
            'nr_llm' => '0.45.0-0.55.99',
        ],
        'suggests' => [
            'dashboard' => '13.4.0-14.3.99',
        ],
    ],
];
