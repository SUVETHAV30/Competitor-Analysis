/**
 * Firecrawl Node.js - Website Crawler
 * Complete guide to crawling websites with Firecrawl
 * 
 * Installation:
 * npm install @mendable/firecrawl-js
 */

import Firecrawl from '@mendable/firecrawl-js';
import { z } from 'zod';

// Initialize Firecrawl with your API key
const firecrawl = new Firecrawl({ apiKey: 'fc-YOUR_API_KEY' });

// ============================================
// 1. BASIC CRAWL - Crawl entire website
// ============================================
async function basicCrawl() {
  console.log('Starting basic crawl...');
  
  const response = await firecrawl.crawl('https://docs.firecrawl.dev', {
    limit: 10, // Maximum number of pages to crawl
    scrapeOptions: {
      formats: ['markdown', 'html']
    },
    pollInterval: 30 // Check status every 30 seconds
  });
  
  // Process crawled data
  response.data?.forEach(page => {
    console.log(`URL: ${page.metadata?.sourceURL}`);
    console.log(`Title: ${page.metadata?.title}`);
    console.log(`Content: ${page.markdown?.substring(0, 200)}...`);
    console.log('-'.repeat(80));
  });
  
  return response;
}


// ============================================
// 2. ADVANCED CRAWL - With custom options
// ============================================
async function advancedCrawl() {
  console.log('Starting advanced crawl...');
  
  const response = await firecrawl.crawl('https://example.com', {
    limit: 50,
    maxDepth: 3, // Crawl up to 3 levels deep
    scrapeOptions: {
      formats: ['markdown', 'html', 'links'],
      onlyMainContent: true, // Extract only main content
      includeTags: ['article', 'main', 'div'],
      excludeTags: ['nav', 'footer', 'aside'],
      waitFor: 2000 // Wait 2 seconds for JavaScript to load
    },
    // Crawl configuration
    allowBackwardLinks: false, // Don't follow links to parent pages
    allowExternalLinks: false, // Stay within the domain
    ignoreSitemap: false // Use sitemap if available
  });
  
  return response;
}


// ============================================
// 3. ASYNC CRAWL - For large websites
// ============================================
async function asyncCrawl() {
  console.log('Starting async crawl job...');
  
  // Start crawl job
  const job = await firecrawl.asyncCrawlUrl('https://example.com', {
    limit: 100,
    scrapeOptions: {
      formats: ['markdown']
    }
  });
  
  const jobId = job.id;
  console.log(`Crawl job started: ${jobId}`);
  
  // Check status periodically
  while (true) {
    const status = await firecrawl.checkCrawlStatus(jobId);
    
    if (status.status === 'completed') {
      console.log('Crawl completed!');
      return status.data;
    } else if (status.status === 'failed') {
      console.log('Crawl failed!');
      return null;
    } else {
      console.log(`Status: ${status.status} - Progress: ${status.completed || 0}/${status.total || '?'}`);
      await new Promise(resolve => setTimeout(resolve, 10000));
    }
  }
}


// ============================================
// 4. CRAWL WITH SUBDOMAIN SUPPORT
// ============================================
async function crawlWithSubdomains() {
  console.log('Crawling with subdomain support...');
  
  const response = await firecrawl.crawl('https://example.com', {
    limit: 100,
    scrapeOptions: {
      formats: ['markdown']
    },
    // Allow crawling subdomains like blog.example.com
    allowSubdomains: true,
    // Or use crawlEntireDomain for more comprehensive crawling
    crawlEntireDomain: true
  });
  
  return response;
}


// ============================================
// 5. CRAWL WITH FILTERS
// ============================================
async function crawlWithFilters() {
  console.log('Crawling with filters...');
  
  const response = await firecrawl.crawl('https://example.com', {
    limit: 50,
    scrapeOptions: {
      formats: ['markdown']
    },
    // Only crawl URLs matching these patterns
    includePaths: ['/blog/*', '/docs/*'],
    // Exclude URLs matching these patterns
    excludePaths: ['/admin/*', '/private/*'],
    // Ignore specific query parameters
    ignoreQueryParameters: ['utm_source', 'ref']
  });
  
  return response;
}


// ============================================
// 6. EXTRACT STRUCTURED DATA WHILE CRAWLING
// ============================================
async function crawlWithExtraction() {
  console.log('Crawling with data extraction...');
  
  // Define schema using Zod
  const blogPostSchema = z.object({
    title: z.string().describe('The blog post title'),
    author: z.string().describe('The author name'),
    date: z.string().describe('Publication date'),
    summary: z.string().describe('Brief summary of the post'),
    tags: z.array(z.string()).describe('List of tags')
  });
  
  const response = await firecrawl.crawl('https://example.com/blog', {
    limit: 20,
    scrapeOptions: {
      formats: [
        'markdown',
        {
          type: 'json',
          schema: blogPostSchema
        }
      ]
    }
  });
  
  // Access extracted structured data
  response.data?.forEach(page => {
    if (page.json) {
      console.log(`Title: ${page.json.title}`);
      console.log(`Author: ${page.json.author}`);
      console.log(`Tags: ${page.json.tags.join(', ')}`);
    }
  });
  
  return response;
}


// ============================================
// 7. CRAWL WITH CACHING
// ============================================
async function crawlWithCache() {
  console.log('Crawling with cache...');
  
  const response = await firecrawl.crawl('https://example.com', {
    limit: 50,
    scrapeOptions: {
      formats: ['markdown'],
      // Use cached data up to 7 days old
      maxAge: 604800 // 7 days in seconds
    }
  });
  
  return response;
}


// ============================================
// 8. MAP WEBSITE FIRST, THEN CRAWL
// ============================================
async function mapThenCrawl() {
  console.log('Mapping website...');
  
  // Step 1: Map the website to get all URLs
  const mapResult = await firecrawl.map('https://example.com', {
    search: 'documentation' // Optional: search for specific pages
  });
  
  console.log('Found URLs:');
  mapResult.links?.forEach(link => {
    console.log(`- ${link.url} (${link.title})`);
  });
  
  // Step 2: Crawl specific URLs
  const urlsToCrawl = mapResult.links?.slice(0, 10).map(link => link.url) || [];
  
  const results = [];
  for (const url of urlsToCrawl) {
    const doc = await firecrawl.scrape(url, {
      formats: ['markdown']
    });
    results.push(doc);
  }
  
  return results;
}


// ============================================
// 9. CRAWL WITH AUTHENTICATION
// ============================================
async function crawlAuthenticated() {
  console.log('Crawling with authentication...');
  
  const response = await firecrawl.crawl('https://example.com', {
    limit: 20,
    scrapeOptions: {
      formats: ['markdown'],
      headers: {
        'Authorization': 'Bearer YOUR_TOKEN',
        'Cookie': 'session=abc123'
      }
    }
  });
  
  return response;
}


// ============================================
// 10. CRAWL WITH ACTIONS (Interact with page)
// ============================================
async function crawlWithActions() {
  console.log('Crawling with page interactions...');
  
  const response = await firecrawl.scrape('https://example.com', {
    formats: ['markdown', 'screenshot'],
    actions: [
      { type: 'wait', milliseconds: 2000 },
      { type: 'click', selector: 'button#load-more' },
      { type: 'wait', milliseconds: 2000 },
      { type: 'scroll', direction: 'down' },
      { type: 'screenshot' }
    ]
  });
  
  return response;
}


// ============================================
// 11. BATCH SCRAPE MULTIPLE URLS
// ============================================
async function batchScrape() {
  console.log('Batch scraping URLs...');
  
  const job = await firecrawl.batchScrapeUrls(
    [
      'https://example.com/page1',
      'https://example.com/page2',
      'https://example.com/page3'
    ],
    {
      formats: ['markdown', 'html']
    }
  );
  
  // Check status
  const jobId = job.id;
  
  while (true) {
    const status = await firecrawl.checkBatchScrapeStatus(jobId);
    
    if (status.status === 'completed') {
      return status.data;
    } else if (status.status === 'failed') {
      return null;
    }
    
    await new Promise(resolve => setTimeout(resolve, 5000));
  }
}


// ============================================
// 12. SEARCH AND SCRAPE
// ============================================
async function searchAndScrape() {
  console.log('Searching and scraping...');
  
  // Search the web and get content
  const searchResults = await firecrawl.search('what is firecrawl?', {
    limit: 5,
    scrapeOptions: {
      formats: ['markdown', 'links']
    }
  });
  
  searchResults.data?.forEach(result => {
    console.log(`Title: ${result.title}`);
    console.log(`URL: ${result.url}`);
    console.log(`Content: ${result.markdown?.substring(0, 200)}...`);
    console.log('-'.repeat(80));
  });
  
  return searchResults;
}


// ============================================
// 13. EXTRACT FROM MULTIPLE PAGES
// ============================================
async function extractFromMultiplePages() {
  console.log('Extracting from multiple pages...');
  
  // Define schema
  const companySchema = z.object({
    company_mission: z.string(),
    is_open_source: z.boolean(),
    is_in_yc: z.boolean()
  });
  
  const result = await firecrawl.extract({
    urls: [
      'https://firecrawl.dev/*',
      'https://docs.firecrawl.dev/',
      'https://www.ycombinator.com/companies'
    ],
    prompt: 'Extract the company mission, whether it is open source, and whether it is in Y Combinator from the page.',
    schema: companySchema
  });
  
  console.log('Extracted data:', result.data);
  
  return result;
}


// ============================================
// 14. CRAWL AND WATCH (Real-time monitoring)
// ============================================
async function crawlAndWatch() {
  console.log('Setting up crawl with real-time monitoring...');
  
  const crawlWatcher = firecrawl.crawlAndWatch('https://example.com', {
    limit: 20,
    scrapeOptions: {
      formats: ['markdown']
    }
  });
  
  // Listen to events
  crawlWatcher.on('started', (data) => {
    console.log('Crawl started:', data);
  });
  
  crawlWatcher.on('page', (page) => {
    console.log('Page scraped:', page.metadata?.sourceURL);
  });
  
  crawlWatcher.on('completed', (data) => {
    console.log('Crawl completed!');
    console.log(`Total pages: ${data.total}`);
  });
  
  crawlWatcher.on('failed', (error) => {
    console.error('Crawl failed:', error);
  });
  
  return crawlWatcher;
}


// ============================================
// EXAMPLE USAGE
// ============================================
async function main() {
  // Replace with your API key
  // Get it from: https://firecrawl.dev
  
  try {
    // Example 1: Basic crawl
    console.log('Example 1: Basic Crawl');
    // await basicCrawl();
    
    // Example 2: Advanced crawl with filters
    console.log('\nExample 2: Advanced Crawl');
    // await advancedCrawl();
    
    // Example 3: Crawl with structured data extraction
    console.log('\nExample 3: Crawl with Data Extraction');
    // await crawlWithExtraction();
    
    // Example 4: Map then selective crawl
    console.log('\nExample 4: Map and Crawl');
    // await mapThenCrawl();
    
    // Example 5: Search and scrape
    console.log('\nExample 5: Search and Scrape');
    // await searchAndScrape();
    
    console.log('\nDone! Uncomment the functions you want to test.');
  } catch (error) {
    console.error('Error:', error.message);
  }
}

// Run examples
main();

// Export functions for use in other modules
export {
  basicCrawl,
  advancedCrawl,
  asyncCrawl,
  crawlWithSubdomains,
  crawlWithFilters,
  crawlWithExtraction,
  crawlWithCache,
  mapThenCrawl,
  crawlAuthenticated,
  crawlWithActions,
  batchScrape,
  searchAndScrape,
  extractFromMultiplePages,
  crawlAndWatch
};