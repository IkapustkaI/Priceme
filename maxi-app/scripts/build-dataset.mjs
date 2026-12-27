import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const scriptDir = dirname(fileURLToPath(import.meta.url))
const appDir = resolve(scriptDir, '..')
const dataDir = resolve(appDir, '..', 'Data')
const publicDataDir = resolve(appDir, 'public', 'data')

const defaultDatasets = [
  {
    source: resolve(dataDir, 'magnit_products_uritskogo50.csv'),
    target: resolve(publicDataDir, 'products-magnit.json')
  },
  {
    source: resolve(dataDir, 'maxi_products_all.csv'),
    target: resolve(publicDataDir, 'products-maxi.json')
  }
]

function parseCsv(text) {
  const rows = []
  let row = []
  let field = ''
  let inQuotes = false

  const source = text.replace(/^\uFEFF/, '')

  for (let index = 0; index < source.length; index += 1) {
    const char = source[index]

    if (inQuotes) {
      if (char === '"') {
        if (source[index + 1] === '"') {
          field += '"'
          index += 1
        } else {
          inQuotes = false
        }
      } else {
        field += char
      }
      continue
    }

    if (char === '"') {
      inQuotes = true
    } else if (char === ',') {
      row.push(field)
      field = ''
    } else if (char === '\n') {
      row.push(field)
      rows.push(row)
      row = []
      field = ''
    } else if (char !== '\r') {
      field += char
    }
  }

  if (field.length > 0 || row.length > 0) {
    row.push(field)
    rows.push(row)
  }

  return rows
}

const requiredColumns = [
  'product',
  'category',
  'subcategory',
  'category_id',
  'price',
  'price_type',
  'quantity',
  'quantity_unit',
  'price_per_unit',
  'comparison_unit',
  'image',
]

function buildDataset(sourcePath, targetPath) {
  const csv = readFileSync(sourcePath, 'utf8')
  const [headerRow, ...dataRows] = parseCsv(csv)
  const headers = headerRow.map(name => name.trim())

  for (const column of requiredColumns) {
    if (!headers.includes(column)) {
      throw new Error(`В CSV не найдена колонка "${column}"`)
    }
  }

  const indexByColumn = Object.fromEntries(
    headers.map((name, index) => [name, index])
  )

  const products = []
  let skipped = 0

  for (const row of dataRows) {
    if (row.length === 1 && row[0].trim() === '') continue

    const get = column => (row[indexByColumn[column]] ?? '').trim()
    const product = get('product')
    const price = Number(get('price'))
    const pricePerUnit = Number(get('price_per_unit'))
    const quantity = Number(get('quantity'))
    const categoryId = Number(get('category_id'))
    const rawProductId = get('product_id')
    const sourceProductId = rawProductId === '' ? NaN : Number(rawProductId)

    if (
      !product ||
      !Number.isFinite(price) ||
      !Number.isFinite(pricePerUnit)
    ) {
      skipped += 1
      continue
    }

    products.push({
      id: Number.isFinite(sourceProductId)
        ? sourceProductId
        : products.length + 1,
      product,
      category: get('category'),
      subcategory: get('subcategory'),
      category_id: Number.isFinite(categoryId) ? categoryId : 0,
      price,
      price_type: get('price_type'),
      quantity: Number.isFinite(quantity) ? quantity : 1,
      quantity_unit: get('quantity_unit'),
      price_per_unit: pricePerUnit,
      comparison_unit: get('comparison_unit'),
      image: get('image'),
    })
  }

  mkdirSync(dirname(targetPath), { recursive: true })
  writeFileSync(targetPath, JSON.stringify(products), 'utf8')

  const categories = new Set(products.map(product => product.category))

  console.log(`Источник: ${sourcePath}`)
  console.log(`Файл: ${targetPath}`)
  console.log(
    `Товаров: ${products.length}, категорий: ${categories.size}, пропущено строк: ${skipped}`
  )
}

const [sourceArg, targetArg] = process.argv.slice(2)

if (sourceArg) {
  buildDataset(
    resolve(sourceArg),
    resolve(targetArg ?? defaultDatasets[0].target)
  )
} else {
  for (const dataset of defaultDatasets) {
    buildDataset(dataset.source, dataset.target)
  }
}
