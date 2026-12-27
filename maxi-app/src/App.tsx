import { useEffect, useMemo, useRef, useState } from 'react'
import {
  Search,
  ShoppingCart,
  Menu,
  X,
  ChevronLeft,
  ChevronRight,
  ChevronDown,
  Heart,
  Tag,
  Package,
  Grid3X3,
  Store,
  Building2,
  SlidersHorizontal,
  ArrowLeft,
  Plus,
  Check,
  Trash2
} from 'lucide-react'
import './App.css'

type Product = {
  id: number
  product: string
  category: string
  subcategory: string
  category_id: number
  price: number
  price_type: string
  quantity: number
  quantity_unit: string
  price_per_unit: number
  comparison_unit: string
  image: string
}

type CategoryStyle = {
  emoji: string
  color: string
}

type SetRule = {
  category: string
  subcategory?: string
  query?: string
}

type SetTemplate = {
  id: string
  title: string
  description: string
  emoji: string
  color: string
  rules: SetRule[]
}

type ProductSet = SetTemplate & {
  items: Product[]
  total: number
}

type CartLine = {
  product: Product
  quantity: number
}

const PAGE_SIZE = 24
const HERO_SLIDE_INTERVAL = 10000

const categoryStyles: Record<string, CategoryStyle> = {
  // Магнит
  'Сладости': { emoji: '🍬', color: '#FCEBFA' },
  'Алкоголь': { emoji: '🍷', color: '#F3E8F5' },
  'Молочный прилавок': { emoji: '🥛', color: '#E8EDFF' },
  'Бакалея': { emoji: '🛒', color: '#F0EAFE' },
  'Для дома и не только': { emoji: '🏠', color: '#E8F1F1' },
  'Гигиена и уход': { emoji: '🧴', color: '#FDEBF3' },
  'Вода и напитки': { emoji: '💧', color: '#E5F3FF' },
  'Чай, кофе, какао': { emoji: '☕', color: '#F1E8E1' },
  'Консервы': { emoji: '🥫', color: '#FFF0E5' },
  'Для детей': { emoji: '🍼', color: '#FCEBFA' },
  'Птица, мясо': { emoji: '🍗', color: '#FCE8E8' },
  'Заморозка': { emoji: '🧊', color: '#E5F4FF' },
  'Для животных': { emoji: '🐾', color: '#F5EEDF' },
  'Овощи и фрукты': { emoji: '🥦', color: '#E8F4E5' },
  'Рыба, морепродукты': { emoji: '🐟', color: '#E5F1ED' },
  'Снеки': { emoji: '🍿', color: '#FFF2D9' },
  'Готовая еда': { emoji: '🍱', color: '#FCEBDD' },
  'Хлеб и выпечка': { emoji: '🍞', color: '#F8EBD9' },
  // Макси
  'Сладости и торты': { emoji: '🍰', color: '#FCEBFA' },
  'Красота и гигиена': { emoji: '💄', color: '#FDEBF3' },
  'Молоко, сыр, яйца': { emoji: '🥛', color: '#E8EDFF' },
  'Товары для дома': { emoji: '🏠', color: '#E8F1F1' },
  'Для детей и мам': { emoji: '🍼', color: '#FCEBFA' },
  'Консервы и соусы': { emoji: '🥫', color: '#F0EAFE' },
  'Канцтовары': { emoji: '✏️', color: '#EAF2FF' },
  'Одежда и обувь': { emoji: '👕', color: '#EDEBFF' },
  'Чипсы, снеки и орехи': { emoji: '🍿', color: '#FFF2D9' },
  'Чистота и порядок': { emoji: '🧽', color: '#E8F1F1' },
  'Рыба и морепродукты': { emoji: '🐟', color: '#E5F1ED' },
  'Диетика и диабетика': { emoji: '🥗', color: '#E8F4E5' },
  'Дачный сезон': { emoji: '🌱', color: '#E9F4E4' },
  'Заморозка, мороженое': { emoji: '🧊', color: '#E5F4FF' },
  'Автотовары': { emoji: '🚗', color: '#E9EDF3' },
  'Колбасы, сосиски, деликатесы': { emoji: '🥓', color: '#FCE8E8' },
  'Мясо, птица': { emoji: '🥩', color: '#FCE8E8' },
  'Наши марки': { emoji: '🏷️', color: '#EEEAFE' },
  'Акции и скидки': { emoji: '🔥', color: '#FFECE4' },
  'Новинки': { emoji: '✨', color: '#FDF3DA' },
  'Местные продукты': { emoji: '🌾', color: '#F1EEDF' },
  'Спорт и отдых': { emoji: '⚽', color: '#E7F5EE' },
  'Собственное производство': { emoji: '👨‍🍳', color: '#F8EEDD' },
  'Здоровое и полезное': { emoji: '🥑', color: '#E8F4E5' },
  'Скидки каталога': { emoji: '💸', color: '#FFECE4' }
}

const defaultCategoryStyle: CategoryStyle = {
  emoji: '🛒',
  color: '#F0EAFE'
}

const getCategoryStyle = (category: string): CategoryStyle =>
  categoryStyles[category] ?? defaultCategoryStyle

type DropdownName = 'store' | 'address' | 'sort' | null

const sortOptions = [
  { value: 'unit', label: 'Сначала выгодные' },
  { value: 'price', label: 'Сначала дешевле' },
  { value: 'name', label: 'По названию' }
]

const magnitSetTemplates: SetTemplate[] = [
  {
    id: 'breakfast',
    title: 'Завтрак',
    description: 'Молоко, яйца, хлеб, масло и чай для семейного утра',
    emoji: '🍳',
    color: '#FFF4D9',
    rules: [
      {
        category: 'Молочный прилавок',
        subcategory: 'Молоко и сливки',
        query: 'молоко'
      },
      { category: 'Молочный прилавок', subcategory: 'Яйца' },
      { category: 'Хлеб и выпечка', subcategory: 'Просто хлеб' },
      {
        category: 'Молочный прилавок',
        subcategory: 'Масло и маргарин',
        query: 'масло сливочное'
      },
      { category: 'Чай, кофе, какао', subcategory: 'Чёрный чай' }
    ]
  },
  {
    id: 'dinner',
    title: 'Ужин на двоих',
    description: 'Фарш, макароны, томаты, кетчуп и сок',
    emoji: '🍽️',
    color: '#FCE8E8',
    rules: [
      { category: 'Птица, мясо', subcategory: 'Фарш мясной' },
      { category: 'Бакалея', subcategory: 'Спагетти, лапша, паста' },
      {
        category: 'Овощи и фрукты',
        subcategory: 'Помидоры и огурцы',
        query: 'томат'
      },
      { category: 'Бакалея', subcategory: 'Кетчуп и томатные соусы' },
      {
        category: 'Вода и напитки',
        subcategory: 'Фруктовые и ягодные соки',
        query: 'сок'
      }
    ]
  },
  {
    id: 'snack',
    title: 'Перекус в дорогу',
    description: 'Чипсы, орехи, печенье, шоколад и вода',
    emoji: '🥪',
    color: '#FFF2D9',
    rules: [
      { category: 'Снеки', subcategory: 'Чипсы' },
      { category: 'Сладости', subcategory: 'Орехи' },
      { category: 'Вода и напитки', subcategory: 'Вода без газа' },
      { category: 'Сладости', subcategory: 'Печенье' },
      { category: 'Сладости', subcategory: 'Шоколад' }
    ]
  },
  {
    id: 'pantry',
    title: 'Домашние запасы',
    description: 'Сахар, крупы, мука, тушёнка и чай на неделю',
    emoji: '🏠',
    color: '#F0EAFE',
    rules: [
      { category: 'Бакалея', subcategory: 'Сахар', query: 'песок' },
      { category: 'Бакалея', subcategory: 'Гречка' },
      { category: 'Бакалея', subcategory: 'Рис' },
      { category: 'Бакалея', subcategory: 'Мука' },
      { category: 'Консервы', subcategory: 'Тушенка' },
      { category: 'Чай, кофе, какао', subcategory: 'Чёрный чай' }
    ]
  },
  {
    id: 'baby',
    title: 'Всё для малыша',
    description: 'Каша, подгузники, игрушка и сок для ребёнка',
    emoji: '👶',
    color: '#FCEBFA',
    rules: [
      { category: 'Для детей', subcategory: 'Безмолочные каши' },
      { category: 'Для детей', subcategory: 'Подгузники' },
      { category: 'Для детей', query: 'игрушка' },
      {
        category: 'Для детей',
        subcategory: 'Соки и нектары',
        query: 'сок'
      }
    ]
  },
  {
    id: 'home',
    title: 'Чистота и уют',
    description: 'Порошок, пакеты, полотенце и батарейки для дома',
    emoji: '🧹',
    color: '#E8F1F1',
    rules: [
      {
        category: 'Для дома и не только',
        subcategory: 'Стиральный порошок'
      },
      {
        category: 'Для дома и не только',
        subcategory: 'Пакеты для мусора'
      },
      {
        category: 'Для дома и не только',
        subcategory: 'Для ванной и сантехники',
        query: 'полотенц'
      },
      {
        category: 'Для дома и не только',
        subcategory: 'Батарейки и сетевые фильтры',
        query: 'батарейк'
      }
    ]
  }
]

const maxiSetTemplates: SetTemplate[] = [
  {
    id: 'breakfast',
    title: 'Завтрак',
    description: 'Молоко, яйца, хлеб, масло и чай для семейного утра',
    emoji: '🍳',
    color: '#FFF4D9',
    rules: [
      { category: 'Молоко, сыр, яйца', query: 'молоко' },
      { category: 'Молоко, сыр, яйца', query: 'яйцо куриное' },
      { category: 'Хлеб и выпечка', query: 'хлеб' },
      { category: 'Молоко, сыр, яйца', query: 'масло сливочное' },
      { category: 'Чай, кофе, какао', query: 'чай' }
    ]
  },
  {
    id: 'dinner',
    title: 'Ужин на двоих',
    description: 'Фарш, макароны, томаты, кетчуп и сок',
    emoji: '🍽️',
    color: '#FCE8E8',
    rules: [
      { category: 'Мясо, птица', query: 'фарш' },
      { category: 'Бакалея', query: 'макарон' },
      { category: 'Овощи и фрукты', query: 'томат' },
      { category: 'Консервы и соусы', query: 'кетчуп' },
      { category: 'Вода и напитки', query: 'сок' }
    ]
  },
  {
    id: 'snack',
    title: 'Перекус в дорогу',
    description: 'Чипсы, орехи, печенье, шоколад и вода',
    emoji: '🥪',
    color: '#FFF2D9',
    rules: [
      { category: 'Чипсы, снеки и орехи', query: 'чипсы' },
      { category: 'Чипсы, снеки и орехи', query: 'орех' },
      { category: 'Вода и напитки', query: 'вода' },
      { category: 'Сладости и торты', query: 'печенье' },
      { category: 'Сладости и торты', query: 'шоколад молочный' }
    ]
  },
  {
    id: 'pantry',
    title: 'Домашние запасы',
    description: 'Сахар, крупы, мука, тушёнка и чай на неделю',
    emoji: '🏠',
    color: '#F0EAFE',
    rules: [
      { category: 'Бакалея', query: 'сахар' },
      { category: 'Бакалея', query: 'греч' },
      { category: 'Бакалея', query: 'рис' },
      { category: 'Бакалея', query: 'мука' },
      { category: 'Консервы и соусы', query: 'тушен' },
      { category: 'Чай, кофе, какао', query: 'чай' }
    ]
  },
  {
    id: 'baby',
    title: 'Всё для малыша',
    description: 'Каша, подгузники, игрушка и сок для ребёнка',
    emoji: '👶',
    color: '#FCEBFA',
    rules: [
      { category: 'Для детей и мам', query: 'каша' },
      { category: 'Для детей и мам', query: 'подгузник' },
      { category: 'Для детей и мам', query: 'игрушка' },
      { category: 'Вода и напитки', query: 'сок' }
    ]
  },
  {
    id: 'home',
    title: 'Чистота и уют',
    description: 'Порошок, пакеты, полотенце и батарейки для дома',
    emoji: '🧹',
    color: '#E8F1F1',
    rules: [
      { category: 'Чистота и порядок', query: 'порошок' },
      { category: 'Чистота и порядок', query: 'пакет' },
      { category: 'Товары для дома', query: 'полотенце' },
      { category: 'Товары для дома', query: 'батарейк' }
    ]
  }
]

type StoreConfig = {
  addresses: string[]
  dataset: string
  datasetLabel: string
  templates: SetTemplate[]
}

const storeConfigs: Record<
  'Магнит — Архангельск' | 'Макси — Архангельск',
  StoreConfig
> = {
  'Магнит — Архангельск': {
    addresses: ['ул. Урицкого, 50 к. 1'],
    dataset: 'data/products-magnit.json',
    datasetLabel: 'Магнита',
    templates: magnitSetTemplates
  },
  'Макси — Архангельск': {
    addresses: ['Урицкого 45'],
    dataset: 'data/products-maxi.json',
    datasetLabel: 'Макси',
    templates: maxiSetTemplates
  }
}

type StoreName = keyof typeof storeConfigs
const DEFAULT_STORE: StoreName = 'Магнит — Архангельск'

const priceTypeLabels: Record<string, string> = {
  '₽/шт': 'за шт.',
  '₽/уп': 'за уп.',
  '₽/100 г': 'за 100 г',
  '₽/кг': 'за кг',
  '₽/Рул': 'за рулон'
}

function formatPriceType(priceType: string) {
  if (!priceType) return ''
  if (priceTypeLabels[priceType]) return priceTypeLabels[priceType]
  const measured = priceType.match(/^₽\/(\d+(?:[.,]\d+)?)(г|кг|мл|л)$/i)
  if (measured) return `за ${measured[1]} ${measured[2]}`
  return priceType.replace(/^₽\//, 'за ')
}

function pluralize(count: number, one: string, few: string, many: string) {
  const mod10 = count % 10
  const mod100 = count % 100

  if (mod10 === 1 && mod100 !== 11) return one
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) {
    return few
  }
  return many
}

function matchesSearch(product: Product, query: string) {
  const tokens = query
    .toLowerCase()
    .trim()
    .split(/\s+/)
    .filter(Boolean)

  if (tokens.length === 0) return true

  const haystack = product.product.toLowerCase()
  return tokens.every(token => haystack.includes(token))
}

function ProductImage({
  product,
  variant = 'card',
  eager = false
}: {
  product: Product
  variant?: 'card' | 'cart' | 'hero' | 'set' | 'category'
  eager?: boolean
}) {
  const { emoji } = getCategoryStyle(product.category)
  const [failed, setFailed] = useState(false)

  if (!product.image || failed) {
    if (variant === 'card') {
      return <span className="product-emoji">{emoji}</span>
    }
    if (variant === 'hero') {
      return <span className="hero-product-emoji">{emoji}</span>
    }
    if (variant === 'category') {
      return <span className="category-card-emoji">{emoji}</span>
    }
    return (
      <span className={`photo-fallback photo-fallback-${variant}`}>
        {emoji}
      </span>
    )
  }

  return (
    <img
      className={`product-photo product-photo-${variant}`}
      src={product.image}
      alt={product.product}
      loading={eager ? 'eager' : 'lazy'}
      decoding="async"
      onError={() => setFailed(true)}
    />
  )
}

function App() {
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState<string | null>(null)
  const [reloadKey, setReloadKey] = useState(0)

  const [search, setSearch] = useState('')
  const [activePage, setActivePage] = useState('Выгодные предложения')
  const [activeCategory, setActiveCategory] = useState('Все товары')
  const [cart, setCart] = useState<number[]>([])
  const [favorites, setFavorites] = useState<number[]>([])
  const [mobileMenu, setMobileMenu] = useState(false)
  const [sortBy, setSortBy] = useState('unit')
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE)
  const [featuredIndex, setFeaturedIndex] = useState(0)
  const [addedProductId, setAddedProductId] = useState<number | null>(null)
  const [addedSetId, setAddedSetId] = useState<string | null>(null)
  const [cartPulse, setCartPulse] = useState(0)

  const addedTimer = useRef<number | null>(null)
  const setTimer = useRef<number | null>(null)
  const datasetCache = useRef(new Map<StoreName, Product[]>())

  const [selectedStore, setSelectedStore] =
    useState<StoreName>(DEFAULT_STORE)
  const [selectedBuilding, setSelectedBuilding] = useState(
    storeConfigs[DEFAULT_STORE].addresses[0]
  )
  const [openDropdown, setOpenDropdown] = useState<DropdownName>(null)

  useEffect(() => {
    let cancelled = false
    const cached = datasetCache.current.get(selectedStore)

    if (cached) {
      setProducts(cached)
      setLoadError(null)
      setLoading(false)
      return
    }

    setLoading(true)
    setLoadError(null)

    const datasetUrl = `${import.meta.env.BASE_URL}${
      storeConfigs[selectedStore].dataset
    }`

    fetch(datasetUrl)
      .then(response => {
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`)
        }
        return response.json() as Promise<Product[]>
      })
      .then(data => {
        if (cancelled) return
        datasetCache.current.set(selectedStore, data)
        setProducts(data)
        setLoading(false)
      })
      .catch(error => {
        if (cancelled) return
        setLoadError(
          error instanceof Error ? error.message : 'Неизвестная ошибка'
        )
        setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [selectedStore, reloadKey])

  useEffect(() => {
    return () => {
      if (addedTimer.current) window.clearTimeout(addedTimer.current)
      if (setTimer.current) window.clearTimeout(setTimer.current)
    }
  }, [])

  const retryLoad = () => {
    setLoading(true)
    setLoadError(null)
    setReloadKey(key => key + 1)
  }

  const storeConfig = storeConfigs[selectedStore]
  const availableBuildings = storeConfig.addresses
  const currentTemplates = storeConfig.templates

  const handleStoreChange = (store: StoreName) => {
    setOpenDropdown(null)
    if (store === selectedStore) return

    setSelectedStore(store)
    setSelectedBuilding(storeConfigs[store].addresses[0])
    setProducts([])
    setLoading(true)
    setLoadError(null)
    setActiveCategory('Все товары')
    setSearch('')
    setVisibleCount(PAGE_SIZE)
    setFeaturedIndex(0)
    setSortBy('unit')
    setCart([])
    setFavorites([])
    setAddedProductId(null)
    setAddedSetId(null)
    setMobileMenu(false)
  }

  const animateFlyToCart = (
    source: HTMLElement | null | undefined,
    image?: string,
    emoji?: string
  ) => {
    if (!source) return

    const cartButton = document.querySelector<HTMLElement>('.cart-button')
    if (!cartButton) return

    const cardImage =
      source
        .closest('.product-card')
        ?.querySelector<HTMLElement>('.product-image') ?? source
    const startRect = cardImage.getBoundingClientRect()
    const endRect = cartButton.getBoundingClientRect()

    const size = 72
    const startX = startRect.left + startRect.width / 2 - size / 2
    const startY = startRect.top + startRect.height / 2 - size / 2
    const endX = endRect.left + endRect.width / 2 - size / 2
    const endY = endRect.top + endRect.height / 2 - size / 2

    const flyer = document.createElement('div')
    flyer.className = 'fly-to-cart'
    flyer.style.left = `${startX}px`
    flyer.style.top = `${startY}px`
    flyer.style.width = `${size}px`
    flyer.style.height = `${size}px`

    if (image) {
      const imageElement = document.createElement('img')
      imageElement.src = image
      imageElement.alt = ''
      flyer.appendChild(imageElement)
    } else {
      flyer.classList.add('fly-to-cart-emoji')
      flyer.textContent = emoji ?? '🛒'
    }

    document.body.appendChild(flyer)

    const deltaX = endX - startX
    const deltaY = endY - startY

    const animation = flyer.animate(
      [
        {
          transform: 'translate(0, 0) scale(1) rotate(0deg)',
          opacity: 1
        },
        {
          transform: `translate(${deltaX * 0.55}px, ${
            deltaY * 0.55 - 70
          }px) scale(0.8) rotate(8deg)`,
          opacity: 1,
          offset: 0.55
        },
        {
          transform: `translate(${deltaX}px, ${deltaY}px) scale(0.15) rotate(16deg)`,
          opacity: 0.25
        }
      ],
      {
        duration: 650,
        easing: 'cubic-bezier(.2,.75,.3,1)'
      }
    )

    animation.onfinish = () => flyer.remove()
    animation.oncancel = () => flyer.remove()
  }

  const addToCart = (
    product: Product,
    source?: HTMLElement | null
  ) => {
    if (!product || typeof product.id !== 'number') return

    setCart(current => [
      ...current.filter(id => typeof id === 'number'),
      product.id
    ])
    setCartPulse(value => value + 1)
    setAddedProductId(product.id)

    if (addedTimer.current) window.clearTimeout(addedTimer.current)
    addedTimer.current = window.setTimeout(
      () => setAddedProductId(null),
      650
    )

    animateFlyToCart(
      source,
      product.image,
      getCategoryStyle(product.category).emoji
    )
  }

  const addSetToCart = (
    set: ProductSet,
    source?: HTMLElement | null
  ) => {
    const ids = set.items
      .map(item => item.id)
      .filter(id => typeof id === 'number')

    if (ids.length === 0) return

    setCart(current => [
      ...current.filter(id => typeof id === 'number'),
      ...ids
    ])
    setCartPulse(value => value + 1)
    setAddedSetId(set.id)

    if (setTimer.current) window.clearTimeout(setTimer.current)
    setTimer.current = window.setTimeout(
      () => setAddedSetId(null),
      900
    )

    animateFlyToCart(source, undefined, set.emoji)
  }

  const removeFromCart = (productId: number) => {
    setCart(current => current.filter(id => id !== productId))
  }

  const toggleFavorite = (id: number) => {
    setFavorites(current =>
      current.includes(id)
        ? current.filter(item => item !== id)
        : [...current, id]
    )
  }

  const handleSearchChange = (value: string) => {
    setSearch(value)
    setVisibleCount(PAGE_SIZE)
  }

  const handleSortChange = (value: string) => {
    setSortBy(value)
    setVisibleCount(PAGE_SIZE)
  }

  const resetFilters = () => {
    setActiveCategory('Все товары')
    setSearch('')
    setVisibleCount(PAGE_SIZE)
    setOpenDropdown(null)
  }

  const changePage = (page: string) => {
    setActivePage(page)
    setActiveCategory('Все товары')
    setSearch('')
    setVisibleCount(PAGE_SIZE)
    setMobileMenu(false)
    setOpenDropdown(null)
  }

  const openCategory = (category: string) => {
    setActiveCategory(category)
    setSearch('')
    setVisibleCount(PAGE_SIZE)
    setOpenDropdown(null)
  }

  const productById = useMemo(
    () => new Map(products.map(product => [product.id, product])),
    [products]
  )

  const categoryCards = useMemo(() => {
    const stats = new Map<
      string,
      { count: number; minPrice: number; topProduct: Product }
    >()

    for (const product of products) {
      const current = stats.get(product.category)
      if (!current) {
        stats.set(product.category, {
          count: 1,
          minPrice: product.price,
          topProduct: product
        })
      } else {
        current.count += 1
        if (product.price < current.minPrice) {
          current.minPrice = product.price
        }
        if (product.price > current.topProduct.price) {
          current.topProduct = product
        }
      }
    }

    return [...stats.entries()]
      .map(([name, value]) => ({
        name,
        ...getCategoryStyle(name),
        count: value.count,
        minPrice: value.minPrice,
        topProduct: value.topProduct
      }))
      .sort(
        (a, b) =>
          b.count - a.count || a.name.localeCompare(b.name, 'ru')
      )
  }, [products])

  const featuredProducts = useMemo(() => {
    if (products.length === 0) return []

    const grouped = new Map<string, Product[]>()
    for (const product of products) {
      const list = grouped.get(product.category)
      if (list) {
        list.push(product)
      } else {
        grouped.set(product.category, [product])
      }
    }

    return [...grouped.entries()]
      .sort(
        (a, b) =>
          b[1].length - a[1].length || a[0].localeCompare(b[0], 'ru')
      )
      .map(([, items]) => {
        const sensible = items.filter(
          item => item.image && item.price_per_unit >= 1
        )
        const pool = sensible.length > 0 ? sensible : items
        return [...pool].sort(
          (a, b) =>
            a.price_per_unit - b.price_per_unit || a.price - b.price
        )[0]
      })
      .filter((product): product is Product => product !== undefined)
  }, [products])

  useEffect(() => {
    if (
      activePage !== 'Выгодные предложения' ||
      featuredProducts.length <= 1
    ) {
      return
    }

    const timer = window.setTimeout(() => {
      setFeaturedIndex(
        index => (index + 1) % featuredProducts.length
      )
    }, HERO_SLIDE_INTERVAL)

    return () => window.clearTimeout(timer)
  }, [activePage, featuredIndex, featuredProducts.length])

  const featuredProduct =
    featuredProducts.length > 0
      ? featuredProducts[featuredIndex % featuredProducts.length]
      : null

  const currentSortLabel =
    sortOptions.find(option => option.value === sortBy)?.label ??
    sortOptions[0].label

  const readySets = useMemo<ProductSet[]>(() => {
    if (products.length === 0) return []

    return currentTemplates
      .map(template => {
        const used = new Set<number>()
        const items: Product[] = []

        for (const rule of template.rules) {
          const query = rule.query?.toLowerCase()
          let candidates: Product[] = []

          for (const useSubcategory of rule.subcategory
            ? [true, false]
            : [true]) {
            const base = products.filter(
              item =>
                item.category === rule.category &&
                !used.has(item.id) &&
                (!useSubcategory || item.subcategory === rule.subcategory)
            )

            candidates = base.filter(
              item =>
                !query || item.product.toLowerCase().includes(query)
            )

            if (candidates.length === 0) candidates = base
            if (candidates.length > 0) break
          }

          if (candidates.length === 0) continue

          candidates.sort(
            (a, b) =>
              a.price_per_unit - b.price_per_unit || a.price - b.price
          )

          const pick = candidates[0]
          used.add(pick.id)
          items.push(pick)
        }

        const total = items.reduce(
          (sum, item) => sum + item.price,
          0
        )

        return { ...template, items, total }
      })
      .filter(set => set.items.length > 0)
  }, [products, currentTemplates])

  const filteredProducts = useMemo(() => {
    return products.filter(item => {
      const matchesCategory =
        activeCategory === 'Все товары' ||
        item.category === activeCategory

      return matchesCategory && matchesSearch(item, search)
    })
  }, [products, activeCategory, search])

  const displayedProducts = useMemo(() => {
    return [...filteredProducts].sort((a, b) => {
      if (sortBy === 'price') return a.price - b.price
      if (sortBy === 'name') {
        return a.product.localeCompare(b.product, 'ru')
      }
      return a.price_per_unit - b.price_per_unit
    })
  }, [filteredProducts, sortBy])

  const visibleProducts = displayedProducts.slice(0, visibleCount)

  const cartLines = useMemo<CartLine[]>(() => {
    const counts = new Map<number, number>()
    for (const id of cart) {
      counts.set(id, (counts.get(id) ?? 0) + 1)
    }

    const lines: CartLine[] = []
    for (const [id, quantity] of counts) {
      const product = productById.get(id)
      if (product) lines.push({ product, quantity })
    }
    return lines
  }, [cart, productById])

  const cartTotal = cartLines.reduce(
    (total, line) => total + line.product.price * line.quantity,
    0
  )

  const cartCount = cartLines.reduce(
    (count, line) => count + line.quantity,
    0
  )

  const isSearchPage = activePage === 'Поиск по названию'
  const hasSearchQuery = search.trim().length > 0
  const isOffersPage = activePage === 'Выгодные предложения'
  const showCategories =
    isOffersPage && activeCategory === 'Все товары'
  const showProducts =
    (isOffersPage && activeCategory !== 'Все товары') ||
    (isSearchPage && hasSearchQuery)

  return (
    <div className="app">
      {/* ШАПКА */}

      <header className="header">
        <div className="header-inner">
          <button
            className="mobile-menu-button"
            onClick={() => setMobileMenu(!mobileMenu)}
            aria-label="Открыть меню"
          >
            {mobileMenu ? <X size={23} /> : <Menu size={23} />}
          </button>

          <button
            className="logo"
            onClick={() => changePage('Выгодные предложения')}
          >
            <span className="logo-icon">P</span>
            <span className="logo-text">
              <strong>Прайсми</strong>
              <small>выгодные покупки</small>
            </span>
          </button>

          {/* ВЫБОР МАГАЗИНА И АДРЕСА */}

          <div className="header-options">
            <div className="location-dropdown">
              <button
                className="location-select"
                onClick={() =>
                  setOpenDropdown(
                    openDropdown === 'store' ? null : 'store'
                  )
                }
              >
                <Store size={17} />
                <span>{selectedStore}</span>
                <ChevronDown size={16} />
              </button>

              {openDropdown === 'store' && (
                <div className="location-menu">
                  {(Object.keys(storeConfigs) as StoreName[]).map(store => (
                    <button
                      key={store}
                      className={
                        selectedStore === store ? 'selected' : ''
                      }
                      onClick={() => handleStoreChange(store)}
                    >
                      {store}
                    </button>
                  ))}
                </div>
              )}
            </div>

            <div className="location-dropdown">
              <button
                className="location-select"
                onClick={() =>
                  setOpenDropdown(
                    openDropdown === 'address' ? null : 'address'
                  )
                }
              >
                <Building2 size={17} />
                <span>{selectedBuilding}</span>
                <ChevronDown size={16} />
              </button>

              {openDropdown === 'address' && (
                <div className="location-menu">
                  {availableBuildings.map(building => (
                    <button
                      key={building}
                      className={
                        selectedBuilding === building ? 'selected' : ''
                      }
                      onClick={() => {
                        setSelectedBuilding(building)
                        setOpenDropdown(null)
                      }}
                    >
                      {building}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* КОРЗИНА */}

          <div className="header-actions">
            <button
              className="cart-button"
              onClick={() => changePage('Корзина')}
            >
              <ShoppingCart size={19} />
              <span>Корзина</span>
              <b key={cartPulse} className="cart-badge">
                {cartCount}
              </b>
            </button>
          </div>
        </div>

        {/* НАВИГАЦИЯ */}

        <nav className={`navigation ${mobileMenu ? 'navigation-open' : ''}`}>
          <div className="navigation-inner">
            <button
              className={
                activePage === 'Выгодные предложения' ? 'nav-active' : ''
              }
              onClick={() => changePage('Выгодные предложения')}
            >
              <Tag size={17} />
              Выгодные предложения
            </button>

            <button
              className={activePage === 'Готовые сеты' ? 'nav-active' : ''}
              onClick={() => changePage('Готовые сеты')}
            >
              <Grid3X3 size={17} />
              Готовые сеты
            </button>

            <button
              className={
                activePage === 'Поиск по названию' ? 'nav-active' : ''
              }
              onClick={() => changePage('Поиск по названию')}
            >
              <Search size={17} />
              Поиск по названию
            </button>
          </div>
        </nav>
      </header>

      {/* ОСНОВНАЯ ЧАСТЬ */}

      <main className="main">
        {loading ? (
          <section className="content-section">
            <div className="empty-state">
              <Package size={45} />
              <h2>Загружаем каталог…</h2>
              <p>
                Подключаем товары и цены из датасета{' '}
                {storeConfig.datasetLabel}.
              </p>
            </div>
          </section>
        ) : loadError ? (
          <section className="content-section">
            <div className="empty-state">
              <Package size={45} />
              <h2>Не удалось загрузить каталог</h2>
              <p>
                Проверьте, что файл {storeConfig.dataset} доступен ({
                  loadError
                }).
              </p>
              <button className="primary-button" onClick={retryLoad}>
                Повторить загрузку
              </button>
            </div>
          </section>
        ) : activePage === 'Корзина' ? (
          /* КОРЗИНА */

          <section className="content-section cart-section">
            <div className="cart-heading">
              <h1>Корзина</h1>
              {cartCount > 0 && (
                <span>
                  {cartCount}{' '}
                  {pluralize(
                    cartCount,
                    'товар',
                    'товара',
                    'товаров'
                  )}
                </span>
              )}
            </div>

            {cartLines.length === 0 ? (
              <div className="empty-state cart-empty">
                <ShoppingCart size={45} />
                <h2>Корзина пуста</h2>
              </div>
            ) : (
              <>
                <div className="cart-list">
                  {cartLines.map(({ product, quantity }) => (
                    <div className="cart-row" key={product.id}>
                      <div
                        className="cart-emoji"
                        style={{
                          background: getCategoryStyle(product.category)
                            .color
                        }}
                      >
                        <ProductImage product={product} variant="cart" />
                      </div>

                      <div className="cart-info">
                        <strong>{product.product}</strong>
                        <span>
                          {product.category} ·{' '}
                          {product.price.toFixed(2)} ₽{' '}
                          {formatPriceType(product.price_type)}
                        </span>
                      </div>

                      <div className="cart-line-sum">
                        {quantity > 1 && (
                          <span>{quantity} шт.</span>
                        )}
                        <strong>
                          {(product.price * quantity).toFixed(2)} ₽
                        </strong>
                      </div>

                      <button
                        className="remove-button"
                        onClick={() => removeFromCart(product.id)}
                        aria-label="Удалить товар"
                      >
                        <Trash2 size={19} />
                      </button>
                    </div>
                  ))}
                </div>

                <div className="cart-summary">
                  <span>Итого</span>
                  <strong>{cartTotal.toFixed(2)} ₽</strong>
                </div>
              </>
            )}
          </section>
        ) : activePage === 'Готовые сеты' ? (
          /* ГОТОВЫЕ СЕТЫ */

          <section className="content-section">
            <div className="section-heading">
              <div>
                <span className="eyebrow">УДОБНЫЕ ПОКУПКИ</span>
                <h1>Готовые сеты</h1>
                <p>
                  Подборки товаров из каталога {storeConfig.datasetLabel}{' '}
                  для разных ситуаций
                </p>
              </div>
            </div>

            {readySets.length === 0 ? (
              <div className="empty-state">
                <Package size={45} />
                <h2>Не удалось собрать сеты</h2>
                <p>В загруженном каталоге не нашлось подходящих товаров.</p>
              </div>
            ) : (
              <div className="sets-grid">
                {readySets.map(set => (
                  <article className="set-card" key={set.id}>
                    <div
                      className="set-header"
                      style={{ background: set.color }}
                    >
                      <span className="set-emoji">{set.emoji}</span>
                      <div className="set-header-text">
                        <h2>{set.title}</h2>
                        <p>{set.description}</p>
                      </div>
                      <strong className="set-total">
                        {set.total.toFixed(2)} ₽
                      </strong>
                    </div>

                    <ul className="set-products">
                      {set.items.map(item => (
                        <li className="set-product" key={item.id}>
                          <div
                            className="set-product-image"
                            style={{
                              background: getCategoryStyle(item.category).color
                            }}
                          >
                            <ProductImage product={item} variant="set" />
                          </div>

                          <div className="set-product-info">
                            <span>{item.subcategory || item.category}</span>
                            <strong>{item.product}</strong>
                          </div>

                          <b>{item.price.toFixed(2)} ₽</b>
                        </li>
                      ))}
                    </ul>

                    <div className="set-footer">
                      <span>
                        {set.items.length}{' '}
                        {pluralize(
                          set.items.length,
                          'товар',
                          'товара',
                          'товаров'
                        )}
                      </span>
                      <button
                        className={`primary-button set-add-button ${
                          addedSetId === set.id ? 'set-added' : ''
                        }`}
                        onClick={event =>
                          addSetToCart(set, event.currentTarget)
                        }
                      >
                        {addedSetId === set.id ? (
                          <Check size={17} />
                        ) : (
                          <ShoppingCart size={17} />
                        )}
                        {addedSetId === set.id
                          ? 'Добавлено'
                          : 'Добавить сет'}
                      </button>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        ) : (
          /* КАТАЛОГ И ПРЕДЛОЖЕНИЯ */

          <>
            {/* БАННЕР С ТОВАРОМ */}

            {activePage === 'Выгодные предложения' && featuredProduct && (
              <section className="hero hero-carousel">
                <div
                  className="hero-content"
                  key={`hero-content-${featuredProduct.id}`}
                >
                  <span className="hero-label">
                    <Tag size={15} />
                    {featuredProduct.category}
                  </span>
                  <h1>
                    <span>{featuredProduct.product}.</span>
                  </h1>

                  <p>
                    {selectedStore.split(' — ')[0]}, {selectedBuilding} ·{' '}
                    {featuredProduct.price.toFixed(2)} ₽{' '}
                    {formatPriceType(featuredProduct.price_type)}.
                  </p>

                  <button
                    className={`hero-button hero-add-button ${
                      addedProductId === featuredProduct.id
                        ? 'hero-button-added'
                        : ''
                    }`}
                    onClick={event => {
                      const visual = event.currentTarget
                        .closest('.hero')
                        ?.querySelector<HTMLElement>(
                          '.hero-product-visual'
                        )
                      addToCart(featuredProduct, visual ?? event.currentTarget)
                    }}
                  >
                    {addedProductId === featuredProduct.id ? (
                      <Check size={18} />
                    ) : (
                      <ShoppingCart size={18} />
                    )}
                    {addedProductId === featuredProduct.id
                      ? 'Добавлено'
                      : 'В корзину'}
                  </button>
                </div>

                <div className="hero-product">
                  <div className="hero-product-glow"></div>

                  <div
                    className="hero-product-visual"
                    key={`hero-visual-${featuredProduct.id}`}
                  >
                    <ProductImage
                      product={featuredProduct}
                      variant="hero"
                      eager
                    />
                  </div>

                  <div
                    className="hero-sticker"
                    key={`hero-sticker-${featuredProduct.id}`}
                  >
                    <span>
                      Цена за {featuredProduct.comparison_unit}
                    </span>
                    <strong>
                      {featuredProduct.price_per_unit.toFixed(2)} ₽
                    </strong>
                  </div>
                </div>

                {featuredProducts.length > 1 && (
                  <div className="hero-controls">
                    <button
                      className="hero-arrow"
                      onClick={() =>
                        setFeaturedIndex(
                          (featuredIndex -
                            1 +
                            featuredProducts.length) %
                            featuredProducts.length
                        )
                      }
                      aria-label="Предыдущий товар"
                    >
                      <ChevronLeft size={18} />
                    </button>

                    <span className="hero-counter">
                      {featuredIndex + 1} / {featuredProducts.length}
                    </span>

                    <button
                      className="hero-arrow"
                      onClick={() =>
                        setFeaturedIndex(
                          (featuredIndex + 1) %
                            featuredProducts.length
                        )
                      }
                      aria-label="Следующий товар"
                    >
                      <ChevronRight size={18} />
                    </button>
                  </div>
                )}

              </section>
            )}

            {/* ПОИСК ПО НАЗВАНИЮ */}

            {isSearchPage && (
              <section className="content-section">
                <div className="section-heading">
                  <div>
                    <span className="eyebrow">ПОИСК ТОВАРОВ</span>
                    <h1>Найти товар</h1>
                    <p>
                      Введите название продукта, чтобы найти его в каталоге
                    </p>
                  </div>
                </div>

                <div className="catalog-search">
                  <Search size={19} />
                  <input
                    type="text"
                    placeholder="Например, молоко или тунец..."
                    value={search}
                    onChange={event =>
                      handleSearchChange(event.target.value)
                    }
                  />
                  {search && (
                    <button
                      onClick={() => handleSearchChange('')}
                      aria-label="Очистить поиск"
                    >
                      <X size={17} />
                    </button>
                  )}
                </div>

                {!hasSearchQuery && (
                  <div className="empty-state">
                    <Search size={42} />
                    <h2>Введите название товара</h2>
                    <p>
                      Например: молоко, тунец, хлеб или шоколад. Поиск
                      работает по названию товаров из каталога{' '}
                      {storeConfig.datasetLabel}.
                    </p>
                  </div>
                )}
              </section>
            )}

            {/* КАТЕГОРИИ */}

            {showCategories && (
              <section className="content-section">
                <div className="category-count-banner">
                  <strong>
                    Найдено {categoryCards.length}{' '}
                    {pluralize(
                      categoryCards.length,
                      'категория',
                      'категории',
                      'категорий'
                    )}{' '}
                    товаров
                  </strong>
                  <span>
                    {products.length.toLocaleString('ru-RU')} товаров в
                    каталоге — выбирайте категорию и сравнивайте цены
                  </span>
                </div>

                <div className="category-grid">
                  {categoryCards.map(category => (
                    <button
                      className="category-card"
                      key={category.name}
                      onClick={() => openCategory(category.name)}
                    >
                      <div
                        className="category-card-image"
                        style={{ background: category.color }}
                      >
                        <ProductImage
                          product={category.topProduct}
                          variant="category"
                        />
                      </div>

                      <div className="category-card-info">
                        <strong>{category.name}</strong>

                        <span>
                          {category.count}{' '}
                          {pluralize(
                            category.count,
                            'товар',
                            'товара',
                            'товаров'
                          )}
                        </span>

                        <b>от {category.minPrice.toFixed(2)} ₽</b>
                      </div>

                      <ChevronRight
                        className="category-card-arrow"
                        size={19}
                      />
                    </button>
                  ))}
                </div>
              </section>
            )}

            {/* ТОВАРЫ */}

            {showProducts && (
              <section className="content-section">
                {/* НАЗВАНИЕ КАТЕГОРИИ */}
                <div className="category-count-banner category-title-banner">
                  <strong>
                    {isSearchPage ? 'Результаты поиска' : activeCategory}
                  </strong>
                </div>

                {/* ПОИСК ВНУТРИ КАТЕГОРИИ */}
                {!isSearchPage && (
                  <div className="catalog-search">
                    <Search size={19} />
                    <input
                      type="text"
                      placeholder="Поиск внутри категории..."
                      value={search}
                      onChange={event =>
                        handleSearchChange(event.target.value)
                      }
                    />
                    {search && (
                      <button
                        onClick={() => handleSearchChange('')}
                        aria-label="Очистить поиск"
                      >
                        <X size={17} />
                      </button>
                    )}
                  </div>
                )}

                {/* КНОПКА ВОЗВРАТА И СОРТИРОВКА */}
                <div className="category-toolbar">
                  <button
                    className="hero-button"
                    onClick={resetFilters}
                  >
                    <ArrowLeft size={18} />
                    {isSearchPage ? 'Сбросить поиск' : 'Все категории'}
                  </button>

                  <div className="location-dropdown sort-dropdown">
                    <button
                      className="location-select"
                      onClick={() =>
                        setOpenDropdown(
                          openDropdown === 'sort' ? null : 'sort'
                        )
                      }
                      aria-expanded={openDropdown === 'sort'}
                    >
                      <SlidersHorizontal size={17} />
                      <span>{currentSortLabel}</span>
                      <ChevronDown size={16} />
                    </button>

                    {openDropdown === 'sort' && (
                      <div className="location-menu sort-menu">
                        {sortOptions.map(option => (
                          <button
                            key={option.value}
                            className={
                              sortBy === option.value ? 'selected' : ''
                            }
                            onClick={() => {
                              handleSortChange(option.value)
                              setOpenDropdown(null)
                            }}
                          >
                            {option.label}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>

                <div className="results-info">
                  <span>
                    Найдено товаров:{' '}
                    <strong>{displayedProducts.length}</strong>
                  </span>
                  {search.trim() && (
                    <span>Поиск: «{search.trim()}»</span>
                  )}
                  <span>
                    Показано:{' '}
                    <strong>{visibleProducts.length}</strong>
                  </span>
                </div>

                {displayedProducts.length === 0 ? (
                  <div className="empty-state">
                    <Search size={40} />
                    <h2>Ничего не найдено</h2>
                    <p>
                      {isSearchPage
                        ? `По запросу «${search.trim()}» ничего не найдено. Попробуйте изменить запрос.`
                        : 'Попробуйте изменить поисковый запрос или выбрать другую категорию.'}
                    </p>
                    <button
                      className="primary-button"
                      onClick={resetFilters}
                    >
                      {isSearchPage ? 'Очистить поиск' : 'Сбросить фильтры'}
                    </button>
                  </div>
                ) : (
                  <>
                    <div className="product-grid">
                      {visibleProducts.map(product => (
                        <article
                          className="product-card"
                          key={product.id}
                        >
                          <div
                            className="product-image"
                            style={{
                              background: getCategoryStyle(
                                product.category
                              ).color
                            }}
                          >
                            <ProductImage product={product} variant="card" />

                            <button
                              className={`favorite-button ${
                                favorites.includes(product.id)
                                  ? 'favorite-active'
                                  : ''
                              }`}
                              onClick={() => toggleFavorite(product.id)}
                              aria-label="Добавить в избранное"
                            >
                              <Heart
                                size={19}
                                fill={
                                  favorites.includes(product.id)
                                    ? 'currentColor'
                                    : 'none'
                                }
                              />
                            </button>
                          </div>

                          <div className="product-details">
                            <span className="product-category">
                              {product.category}
                            </span>

                            <h3>{product.product}</h3>

                            <div className="unit-price">
                              <span>
                                Цена за {product.comparison_unit}
                              </span>
                              <strong>
                                {product.price_per_unit.toFixed(2)} ₽
                              </strong>
                            </div>

                            <div className="product-bottom">
                              <div className="product-price">
                                <strong>
                                  {product.price.toFixed(2)} ₽
                                </strong>
                                <span>
                                  {formatPriceType(product.price_type)}
                                </span>
                              </div>

                              <button
                                className={`add-button ${
                                  addedProductId === product.id
                                    ? 'add-button-added'
                                    : ''
                                }`}
                                onClick={event =>
                                  addToCart(product, event.currentTarget)
                                }
                                aria-label="Добавить в корзину"
                              >
                                {addedProductId === product.id ? (
                                  <Check size={20} />
                                ) : (
                                  <Plus size={20} />
                                )}
                              </button>
                            </div>
                          </div>
                        </article>
                      ))}
                    </div>

                    {visibleProducts.length <
                      displayedProducts.length && (
                      <div className="load-more">
                        <button
                          className="primary-button"
                          onClick={() =>
                            setVisibleCount(count => count + PAGE_SIZE)
                          }
                        >
                          Показать ещё
                          <ChevronDown size={17} />
                        </button>
                        <span>
                          Показано {visibleProducts.length} из{' '}
                          {displayedProducts.length}
                        </span>
                      </div>
                    )}
                  </>
                )}
              </section>
            )}
          </>
        )}
      </main>

      {/* ПОДВАЛ */}

      <footer className="footer">
        <div className="footer-inner">
          <div className="footer-logo">
            <span className="logo-icon">P</span>
            <strong>Прайсми</strong>
          </div>

          <span>© 2027 Прайсми. Все права защищены.</span>
        </div>
      </footer>
    </div>
  )
}

export default App
