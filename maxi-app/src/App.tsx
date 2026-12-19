
import { useState } from 'react'
import {
  Search,
  ShoppingCart,
  Menu,
  X,
  ChevronRight,
  ChevronDown,
  Heart,
  ArrowRight,
  Tag,
  Package,
  Grid3X3,
  Store,
  Building2,
  SlidersHorizontal,
  ArrowLeft,
  Plus,
  Trash2
} from 'lucide-react'
import './App.css'

type Product = {
  id: number
  product: string
  category: string
  price: number
  price_per_unit: number
  price_type: string
  comparison_unit: string
  emoji: string
  color: string
  discount?: number
}


const demoProducts: Product[] = [
  {
    id: 1,
    product: 'Тунец филе в масле Щедрая бухта 185г',
    category: 'Рыбные консервы',
    price: 169.99,
    price_per_unit: 91.89,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🐟',
    color: '#E9E4FF',
    discount: 19
  },
  {
    id: 2,
    product: 'Свинина тушеная Сытый боярин 338г',
    category: 'Мясные консервы',
    price: 149.99,
    price_per_unit: 44.37,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🥫',
    color: '#F0EAFE',
    discount: 15
  },
  {
    id: 3,
    product: 'Макароны из твердых сортов пшеницы 450г',
    category: 'Макаронные изделия',
    price: 79.99,
    price_per_unit: 17.78,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🍝',
    color: '#F4EFFF'
  },
  {
    id: 4,
    product: 'Молоко питьевое 3,2% 1л',
    category: 'Молочные продукты',
    price: 89.99,
    price_per_unit: 89.99,
    price_type: 'за шт.',
    comparison_unit: '1 л',
    emoji: '🥛',
    color: '#E8EDFF'
  },
  {
    id: 5,
    product: 'Рис длиннозерный 900г',
    category: 'Крупы',
    price: 99.99,
    price_per_unit: 11.11,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🍚',
    color: '#F1EEFF'
  },
  {
    id: 6,
    product: 'Масло подсолнечное 1 л',
    category: 'Масла',
    price: 129.99,
    price_per_unit: 129.99,
    price_type: 'за шт.',
    comparison_unit: '1 л',
    emoji: '🫒',
    color: '#F5F0DC'
  },

  // МОЛОЧНЫЕ ПРОДУКТЫ
  {
    id: 7,
    product: 'Кефир 2,5% 1л',
    category: 'Молочные продукты',
    price: 84.99,
    price_per_unit: 84.99,
    price_type: 'за шт.',
    comparison_unit: '1 л',
    emoji: '🥛',
    color: '#E8EDFF'
  },
  {
    id: 8,
    product: 'Сметана 20% 300г',
    category: 'Молочные продукты',
    price: 99.99,
    price_per_unit: 33.33,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🥣',
    color: '#F0F4FF'
  },
  {
    id: 9,
    product: 'Творог 5% 300г',
    category: 'Молочные продукты',
    price: 129.99,
    price_per_unit: 43.33,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🍶',
    color: '#F0F4FF'
  },
  {
    id: 10,
    product: 'Йогурт клубничный 130г',
    category: 'Молочные продукты',
    price: 39.99,
    price_per_unit: 30.76,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🍓',
    color: '#FCEBFA'
  },
  {
    id: 11,
    product: 'Масло сливочное 82,5% 180г',
    category: 'Молочные продукты',
    price: 189.99,
    price_per_unit: 105.55,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🧈',
    color: '#FFF4D9'
  },
  {
    id: 12,
    product: 'Сыр Российский 200г',
    category: 'Молочные продукты',
    price: 219.99,
    price_per_unit: 110,
    price_type: 'за шт.',
    comparison_unit: '100 г',
    emoji: '🧀',
    color: '#FFF4D9'
  },
  {
    id: 13,
    product: 'Сливки питьевые 10% 200мл',
    category: 'Молочные продукты',
    price: 109.99,
    price_per_unit: 55,
    price_type: 'за шт.',
    comparison_unit: '100 мл',
    emoji: '🥛',
    color: '#F0F4FF'
  }
]

const stores = {
  'Макси — Архангельск': ['Урицкого 45'],
  'Магнит — Архангельск': ['Обводный канал 6'],
  'Магнит — Холмогоры': ['Ломоносова 33', 'Галушина 4'],
  'Магнит — Пинега': ['Кудрина 102']
}

type StoreName = keyof typeof stores
type DropdownName = 'store' | 'address' | null

const categoryStyles: Record<string, { emoji: string; color: string }> = {
  'Молочные продукты': { emoji: '🥛', color: '#E8EDFF' },
  'Мясные консервы': { emoji: '🥫', color: '#F0EAFE' },
  'Рыбные консервы': { emoji: '🐟', color: '#E9E4FF' },
  'Макаронные изделия': { emoji: '🍝', color: '#F4EFFF' },
  'Крупы': { emoji: '🍚', color: '#F1EEFF' },
  'Масла': { emoji: '🫒', color: '#F5F0DC' },
  'Мясо': { emoji: '🥩', color: '#FCE8E8' },
  'Птица': { emoji: '🍗', color: '#FFF0DF' },
  'Колбасы и деликатесы': { emoji: '🥓', color: '#FCE8E8' },
  'Сыры': { emoji: '🧀', color: '#FFF4D9' },
  'Творог и творожные продукты': { emoji: '🍶', color: '#F0F4FF' },
  'Йогурты и десерты': { emoji: '🍨', color: '#FCEBFA' },
  'Яйца': { emoji: '🥚', color: '#FFF3D9' },
  'Хлеб и выпечка': { emoji: '🍞', color: '#F8EBD9' },
  'Замороженные продукты': { emoji: '🧊', color: '#E5F4FF' },
  'Овощи': { emoji: '🥦', color: '#E8F4E5' },
  'Фрукты': { emoji: '🍎', color: '#FCE8E8' },
  'Ягоды': { emoji: '🍓', color: '#FCE8EF' },
  'Грибы': { emoji: '🍄', color: '#F4EDE5' },
  'Орехи и сухофрукты': { emoji: '🥜', color: '#F5EBDD' },
  'Сладости': { emoji: '🍬', color: '#FCEBFA' },
  'Шоколад': { emoji: '🍫', color: '#F1E5DD' },
  'Печенье и вафли': { emoji: '🍪', color: '#F8EBDD' },
  'Торты и пирожные': { emoji: '🍰', color: '#FCEBFA' },
  'Снеки и чипсы': { emoji: '🍿', color: '#FFF2D9' },
  'Соусы и приправы': { emoji: '🫙', color: '#E9F1E8' },
  'Специи': { emoji: '🌶️', color: '#FCE8E8' },
  'Чай': { emoji: '🍵', color: '#E8F1E5' },
  'Кофе': { emoji: '☕', color: '#F1E8E1' },
  'Вода': { emoji: '💧', color: '#E5F3FF' },
  'Соки и напитки': { emoji: '🧃', color: '#FFF0DF' },
  'Бакалея': { emoji: '🛒', color: '#F0EAFE' },
  'Детское питание': { emoji: '🍼', color: '#FCEBFA' },
  'Товары для дома': { emoji: '🧽', color: '#E8F1F1' },
  'Стритфуд и готовая еда': { emoji: '🍔', color: '#FCEBDD' }
}

const categories = Object.keys(categoryStyles)

function App() {
  const [search, setSearch] = useState('')
  const [activePage, setActivePage] = useState('Выгодные предложения')
  const [activeCategory, setActiveCategory] = useState('Все товары')
  const [cart, setCart] = useState<number[]>([])
  const [favorites, setFavorites] = useState<number[]>([])
  const [mobileMenu, setMobileMenu] = useState(false)
  const [sortBy, setSortBy] = useState('unit')

  const [selectedStore, setSelectedStore] = useState<StoreName>(
    'Макси — Архангельск'
  )
  const [selectedBuilding, setSelectedBuilding] = useState(
    stores['Макси — Архангельск'][0]
  )
  const [openDropdown, setOpenDropdown] = useState<DropdownName>(null)

  const availableBuildings = stores[selectedStore]

  const handleStoreChange = (store: StoreName) => {
    setSelectedStore(store)
    setSelectedBuilding(stores[store][0])
    setOpenDropdown(null)
  }

  const addToCart = (id: number) => {
    setCart(current => [...current, id])
  }

  const removeFromCart = (index: number) => {
    setCart(current => current.filter((_, i) => i !== index))
  }

  const toggleFavorite = (id: number) => {
    setFavorites(current =>
      current.includes(id)
        ? current.filter(item => item !== id)
        : [...current, id]
    )
  }

  const changePage = (page: string) => {
    setActivePage(page)
    setActiveCategory('Все товары')
    setSearch('')
    setMobileMenu(false)
    setOpenDropdown(null)
  }

  const filteredProducts = demoProducts.filter(item => {
    const matchesSearch = item.product
      .toLowerCase()
      .includes(search.toLowerCase())

    const matchesCategory =
      activeCategory === 'Все товары' ||
      item.category === activeCategory

    return matchesSearch && matchesCategory
  })

  const displayedProducts = [...filteredProducts].sort((a, b) => {
    if (sortBy === 'price') return a.price - b.price
    if (sortBy === 'name') return a.product.localeCompare(b.product, 'ru')
    return a.price_per_unit - b.price_per_unit
  })

  const cartProducts = cart
    .map(id => demoProducts.find(product => product.id === id))
    .filter((product): product is Product => product !== undefined)

  const cartTotal = cartProducts.reduce(
    (total, product) => total + product.price,
    0
  )

  const categoryCards = categories.map(category => {
    const categoryProducts = demoProducts.filter(
      product => product.category === category
    )

    const minPrice = categoryProducts.length
      ? Math.min(...categoryProducts.map(product => product.price))
      : null

    return {
      name: category,
      emoji: categoryStyles[category].emoji,
      color: categoryStyles[category].color,
      count: categoryProducts.length,
      minPrice
    }
  })

  const showProducts =
    activeCategory !== 'Все товары' ||
    activePage === 'Поиск по названию'

  const featuredProduct = demoProducts[0]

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
                  {(Object.keys(stores) as StoreName[]).map(store => (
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
              <b>{cart.length}</b>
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
        {/* КОРЗИНА */}

        {activePage === 'Корзина' ? (
          <section className="content-section">
            <div className="section-heading">
              <div>
                <span className="eyebrow">ВАШИ ПОКУПКИ</span>
                <h1>Корзина</h1>
                <p>Товары, которые вы добавили для покупки</p>
              </div>

              <button
                className="text-button"
                onClick={() => changePage('Выгодные предложения')}
              >
                <ArrowLeft size={16} />
                Вернуться к покупкам
              </button>
            </div>

            {cartProducts.length === 0 ? (
              <div className="empty-state">
                <ShoppingCart size={45} />
                <h2>Корзина пока пуста</h2>
                <p>
                  Добавьте понравившиеся товары, чтобы сформировать список
                  покупок.
                </p>
                <button
                  className="primary-button"
                  onClick={() => changePage('Выгодные предложения')}
                >
                  Перейти к товарам
                  <ArrowRight size={17} />
                </button>
              </div>
            ) : (
              <div className="cart-list">
                {cartProducts.map((product, index) => (
                  <div className="cart-row" key={`${product.id}-${index}`}>
                    <div
                      className="cart-emoji"
                      style={{ background: product.color }}
                    >
                      {product.emoji}
                    </div>

                    <div className="cart-info">
                      <strong>{product.product}</strong>
                      <span>
                        {product.price.toFixed(2)} ₽ {product.price_type}
                      </span>
                    </div>

                    <button
                      className="remove-button"
                      onClick={() => removeFromCart(index)}
                      aria-label="Удалить товар"
                    >
                      <Trash2 size={19} />
                    </button>
                  </div>
                ))}

                <div className="cart-total">
                  <span>Итого:</span>
                  <strong>{cartTotal.toFixed(2)} ₽</strong>
                </div>

                <button
                  className="primary-button"
                  onClick={() => alert('Оформление заказа пока не реализовано')}
                >
                  Продолжить
                  <ArrowRight size={17} />
                </button>
              </div>
            )}
          </section>

        ) : activePage === 'Готовые сеты' ? (

          /* ГОТОВЫЕ СЕТЫ */

          <section className="content-section">
            <div className="section-heading">
              <div>
                <span className="eyebrow">УДОБНЫЕ ПОКУПКИ</span>
                <h1>Готовые сеты</h1>
                <p>Подборки товаров для разных ситуаций</p>
              </div>
            </div>

            <div className="empty-state">
              <Package size={45} />
              <h2>Скоро здесь появятся готовые сеты</h2>
              <p>
                Мы готовим подборки товаров, которые помогут быстрее
                планировать покупки и экономить.
              </p>
            </div>
          </section>

        ) : (

          /* КАТАЛОГ И ПРЕДЛОЖЕНИЯ */

          <>
            {/* БАННЕР С ТУНЦОМ */}

            {activePage === 'Выгодные предложения' && (
              <section className="hero">
                <div className="hero-content">

                  <h1>
                    <span>{featuredProduct.product}.</span>
                  </h1>

                  <p>
                    {selectedStore.split(' — ')[0]}, {selectedBuilding}.
                  </p>

                  <button
                    className="hero-button"
                    onClick={() => setActiveCategory('Рыбные консервы')}
                  >
                    Подробнее
                    <ArrowRight size={18} />
                  </button>
                </div>

                <div className="hero-product">
                  <div className="hero-product-glow"></div>

                  <span className="hero-product-emoji">
                    {featuredProduct.emoji}
                  </span>

                  <div className="hero-sticker">
                    <span>Цена за {featuredProduct.comparison_unit}</span>
                    <strong>
                      {featuredProduct.price_per_unit.toFixed(2)} ₽
                    </strong>
                  </div>
                </div>
              </section>
            )}

            {/* ПОИСК */}

            {activePage === 'Поиск по названию' && (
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
                    onChange={event => setSearch(event.target.value)}
                  />
                  {search && (
                    <button
                      onClick={() => setSearch('')}
                      aria-label="Очистить поиск"
                    >
                      <X size={17} />
                    </button>
                  )}
                </div>
              </section>
            )}

            {/* КАТЕГОРИИ */}

            {!showProducts && (
              <section className="content-section">
                <div className="category-count-banner">
                  <strong>Найдено {categories.length} категорий товаров</strong>
                  <span>
                    Выбирайте нужную категорию и сравнивайте цены
                  </span>
                </div>

                <div className="category-grid">
                  {categoryCards.map(category => (
                    <button
                      className="category-card"
                      key={category.name}
                      onClick={() => setActiveCategory(category.name)}
                    >
                      <div
                        className="category-card-image"
                        style={{ background: category.color }}
                      >
                        <span>{category.emoji}</span>
                      </div>

                      <div className="category-card-info">
                        <strong>{category.name}</strong>

                        <span>
                          {category.count > 0
                            ? `${category.count} товара`
                            : 'Скоро появятся'}
                        </span>

                        {category.minPrice !== null && (
                          <b>
                            от {category.minPrice.toFixed(2)} ₽
                          </b>
                        )}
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
                  <strong>{activeCategory === 'Все товары' ? 'Результаты поиска' : activeCategory}</strong>
                </div>

                {/* ПОИСК */}
                {activePage !== 'Поиск по названию' && (
                  <div className="catalog-search">
                    <Search size={19} />
                    <input
                      type="text"
                      placeholder="Поиск внутри категории..."
                      value={search}
                      onChange={event => setSearch(event.target.value)}
                    />
                    {search && (
                      <button
                        onClick={() => setSearch('')}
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
                    onClick={() => {
                      setActiveCategory('Все товары')
                      setSearch('')
                    }}
                  >
                    <ArrowLeft size={18} />
                    Все категории
                  </button>

                  <label className="sort-select category-sort-select">
                    <SlidersHorizontal size={17} />

                    <select
                      value={sortBy}
                      onChange={event => setSortBy(event.target.value)}
                    >
                      <option value="unit">Сначала выгодные</option>
                      <option value="price">Сначала дешевле</option>
                      <option value="name">По названию</option>
                    </select>

                    <ChevronDown size={16} />
                  </label>
                </div>


                {displayedProducts.length === 0 ? (
                  <div className="empty-state">
                    <Search size={40} />
                    <h2>Ничего не найдено</h2>
                    <p>
                      Попробуйте изменить поисковый запрос или выбрать
                      другую категорию.
                    </p>
                    <button
                      className="primary-button"
                      onClick={() => {
                        setSearch('')
                        setActiveCategory('Все товары')
                      }}
                    >
                      Сбросить фильтры
                    </button>
                  </div>
                ) : (
                  <div className="product-grid">
                    {displayedProducts.map(product => (
                      <article className="product-card" key={product.id}>
                        <div
                          className="product-image"
                          style={{ background: product.color }}
                        >
                          <span className="product-emoji">
                            {product.emoji}
                          </span>

                          {product.discount && (
                            <span className="discount-badge">
                              −{product.discount}%
                            </span>
                          )}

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
                            <span>Цена за {product.comparison_unit}</span>
                            <strong>
                              {product.price_per_unit.toFixed(2)} ₽
                            </strong>
                          </div>

                          <div className="product-bottom">
                            <div className="product-price">
                              <strong>
                                {product.price.toFixed(2)} ₽
                              </strong>
                              <span>{product.price_type}</span>
                            </div>

                            <button
                              className="add-button"
                              onClick={() => addToCart(product.id)}
                              aria-label="Добавить в корзину"
                            >
                              <Plus size={20} />
                            </button>
                          </div>
                        </div>
                      </article>
                    ))}
                  </div>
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
