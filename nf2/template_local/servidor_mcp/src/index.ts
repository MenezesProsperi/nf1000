#!/usr/bin/env node
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  Tool,
} from '@modelcontextprotocol/sdk/types.js';
import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

class FileSystemServer {
  private server: Server;
  private baseDir: string;

  constructor() {
    this.baseDir = process.env.MCP_BASE_DIR || process.cwd();
    this.server = new Server(
      {
        name: 'mcp-file-server',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.setupHandlers();
  }

  private setupHandlers() {
    this.server.setRequestHandler(ListToolsRequestSchema, async () => ({
      tools: this.getTools(),
    }));

    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      try {
        switch (name) {
          case 'read_file':
            return await this.readFile(args as any);
          case 'write_file':
            return await this.writeFile(args as any);
          case 'list_files':
            return await this.listFiles(args as any);
          case 'delete_file':
            return await this.deleteFile(args as any);
          case 'create_directory':
            return await this.createDirectory(args as any);
          case 'file_info':
            return await this.getFileInfo(args as any);
          case 'search_files':
            return await this.searchFiles(args as any);
          default:
            throw new Error(`Unknown tool: ${name}`);
        }
      } catch (error) {
        return {
          content: [
            {
              type: 'text',
              text: `Error: ${error instanceof Error ? error.message : String(error)}`,
            },
          ],
        };
      }
    });
  }

  private getTools(): Tool[] {
    return [
      {
        name: 'read_file',
        description: 'Read the contents of a file',
        inputSchema: {
          type: 'object',
          properties: {
            path: {
              type: 'string',
              description: 'Path to the file to read (relative to base directory)',
            },
          },
          required: ['path'],
        },
      },
      {
        name: 'write_file',
        description: 'Write content to a file',
        inputSchema: {
          type: 'object',
          properties: {
            path: {
              type: 'string',
              description: 'Path to the file to write (relative to base directory)',
            },
            content: {
              type: 'string',
              description: 'Content to write to the file',
            },
          },
          required: ['path', 'content'],
        },
      },
      {
        name: 'list_files',
        description: 'List files and directories in a given path',
        inputSchema: {
          type: 'object',
          properties: {
            path: {
              type: 'string',
              description: 'Path to list files from (relative to base directory)',
              default: '.',
            },
            recursive: {
              type: 'boolean',
              description: 'Whether to list files recursively',
              default: false,
            },
          },
        },
      },
      {
        name: 'delete_file',
        description: 'Delete a file or empty directory',
        inputSchema: {
          type: 'object',
          properties: {
            path: {
              type: 'string',
              description: 'Path to the file or directory to delete',
            },
          },
          required: ['path'],
        },
      },
      {
        name: 'create_directory',
        description: 'Create a new directory',
        inputSchema: {
          type: 'object',
          properties: {
            path: {
              type: 'string',
              description: 'Path of the directory to create',
            },
          },
          required: ['path'],
        },
      },
      {
        name: 'file_info',
        description: 'Get information about a file or directory',
        inputSchema: {
          type: 'object',
          properties: {
            path: {
              type: 'string',
              description: 'Path to the file or directory',
            },
          },
          required: ['path'],
        },
      },
      {
        name: 'search_files',
        description: 'Search for files by name or content',
        inputSchema: {
          type: 'object',
          properties: {
            pattern: {
              type: 'string',
              description: 'Search pattern (supports wildcards)',
            },
            content: {
              type: 'string',
              description: 'Optional content to search within files',
            },
            path: {
              type: 'string',
              description: 'Starting path for search',
              default: '.',
            },
          },
          required: ['pattern'],
        },
      },
    ];
  }

  private resolvePath(filePath: string): string {
    // Normalizar o caminho removendo . e .. 
    const normalized = path.normalize(filePath);
    
    // Se o caminho é absoluto e começa com /, rejeitar
    if (path.isAbsolute(normalized) && !normalized.startsWith(this.baseDir)) {
      throw new Error('Access denied: Path is outside base directory');
    }
    
    // Resolver o caminho relativo ao baseDir
    const resolved = path.resolve(this.baseDir, normalized);
    
    // Verificar se o caminho resolvido ainda está dentro do baseDir
    const normalizedBase = path.resolve(this.baseDir) + path.sep;
    const normalizedResolved = resolved + path.sep;
    
    if (!normalizedResolved.startsWith(normalizedBase) && resolved !== path.resolve(this.baseDir)) {
      throw new Error('Access denied: Path is outside base directory');
    }
    
    return resolved;
  }

  private async readFile(args: { path: string }) {
    const filePath = this.resolvePath(args.path);
    const content = await fs.readFile(filePath, 'utf-8');
    return {
      content: [
        {
          type: 'text',
          text: content,
        },
      ],
    };
  }

  private async writeFile(args: { path: string; content: string }) {
    const filePath = this.resolvePath(args.path);
    await fs.mkdir(path.dirname(filePath), { recursive: true });
    await fs.writeFile(filePath, args.content, 'utf-8');
    return {
      content: [
        {
          type: 'text',
          text: `File written successfully: ${args.path}`,
        },
      ],
    };
  }

  private async listFiles(args: { path?: string; recursive?: boolean }) {
    const dirPath = this.resolvePath(args.path || '.');
    const files: string[] = [];

    async function walkDir(dir: string, baseDir: string) {
      const entries = await fs.readdir(dir, { withFileTypes: true });
      for (const entry of entries) {
        const fullPath = path.join(dir, entry.name);
        const relativePath = path.relative(baseDir, fullPath);
        
        if (entry.isDirectory()) {
          files.push(`📁 ${relativePath}/`);
          if (args.recursive) {
            await walkDir(fullPath, baseDir);
          }
        } else {
          files.push(`📄 ${relativePath}`);
        }
      }
    }

    await walkDir(dirPath, this.baseDir);
    
    return {
      content: [
        {
          type: 'text',
          text: files.length > 0 ? files.join('\n') : 'No files found',
        },
      ],
    };
  }

  private async deleteFile(args: { path: string }) {
    const filePath = this.resolvePath(args.path);
    const stats = await fs.stat(filePath);
    
    if (stats.isDirectory()) {
      await fs.rmdir(filePath);
    } else {
      await fs.unlink(filePath);
    }
    
    return {
      content: [
        {
          type: 'text',
          text: `Deleted: ${args.path}`,
        },
      ],
    };
  }

  private async createDirectory(args: { path: string }) {
    const dirPath = this.resolvePath(args.path);
    await fs.mkdir(dirPath, { recursive: true });
    return {
      content: [
        {
          type: 'text',
          text: `Directory created: ${args.path}`,
        },
      ],
    };
  }

  private async getFileInfo(args: { path: string }) {
    const filePath = this.resolvePath(args.path);
    const stats = await fs.stat(filePath);
    
    const info = {
      path: args.path,
      type: stats.isDirectory() ? 'directory' : 'file',
      size: stats.size,
      created: stats.birthtime.toISOString(),
      modified: stats.mtime.toISOString(),
      permissions: stats.mode.toString(8).slice(-3),
    };
    
    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify(info, null, 2),
        },
      ],
    };
  }

  private async searchFiles(args: { pattern: string; content?: string; path?: string }) {
    const searchPath = this.resolvePath(args.path || '.');
    const results: string[] = [];
    
    async function search(dir: string, pattern: RegExp, content?: string) {
      const entries = await fs.readdir(dir, { withFileTypes: true });
      
      for (const entry of entries) {
        const fullPath = path.join(dir, entry.name);
        
        if (entry.isDirectory() && !entry.name.startsWith('.')) {
          await search(fullPath, pattern, content);
        } else if (entry.isFile() && pattern.test(entry.name)) {
          if (content) {
            try {
              const fileContent = await fs.readFile(fullPath, 'utf-8');
              if (fileContent.includes(content)) {
                results.push(fullPath);
              }
            } catch {
              // Skip files that can't be read
            }
          } else {
            results.push(fullPath);
          }
        }
      }
    }
    
    const pattern = new RegExp(args.pattern.replace(/\*/g, '.*'), 'i');
    await search(searchPath, pattern, args.content);
    
    return {
      content: [
        {
          type: 'text',
          text: results.length > 0 
            ? `Found ${results.length} file(s):\n${results.map(f => path.relative(this.baseDir, f)).join('\n')}`
            : 'No files found matching the criteria',
        },
      ],
    };
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('MCP File Server running on stdio');
  }
}

const server = new FileSystemServer();
server.run().catch(console.error);