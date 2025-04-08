const { Pool } = require('pg');
require('dotenv').config();

async function setupDatabase() {
    console.log('Setting up PostgreSQL database for Confluence RAG...');

    const connectionString = process.env.POSTGRES_CONNECTION_STRING;
    if (!connectionString) {
        console.error('Error: POSTGRES_CONNECTION_STRING environment variable is not set');
        process.exit(1);
    }

    const pool = new Pool({
        connectionString
    });

    try {
        // Create pgvector extension if not exists
        await pool.query(`
      CREATE EXTENSION IF NOT EXISTS vector;
    `);

        console.log('pgvector extension installed successfully');

        // Close the connection
        await pool.end();

        console.log('Database setup completed successfully');
    } catch (error) {
        console.error('Error setting up database:', error);
        process.exit(1);
    }
}

setupDatabase();