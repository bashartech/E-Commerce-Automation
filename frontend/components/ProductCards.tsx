import { useRouter } from 'next/navigation';

interface Product {
  id: string;
  name: string;
  price: number;
  original_price: number | null;
  image: string;
  sizes: string[];
  stock: number;
  description: string;
}

interface ProductCardsProps {
  products: Product[];
}

export default function ProductCards({ products }: ProductCardsProps) {
  const router = useRouter();

  return (
    <div className="grid grid-cols-1 gap-3 my-3">
      {products.map((product, index) => (
        <div
          key={product.id}
          className="bg-white border border-gray-200 rounded-lg overflow-hidden hover:shadow-md transition-shadow cursor-pointer"
          onClick={() => router.push(`/products/${product.id}`)}
        >
          <div className="flex gap-3 p-3">
            {/* Product Image */}
            <div className="flex-shrink-0">
              <img
                src={product.image || '/placeholder.png'}
                alt={product.name}
                className="w-20 h-20 object-cover rounded"
              />
            </div>

            {/* Product Info */}
            <div className="flex-1 min-w-0">
              <div className="flex items-start justify-between gap-2">
                <h4 className="font-semibold text-sm text-gray-900 line-clamp-1">
                  {index + 1}. {product.name}
                </h4>
                {product.stock > 0 ? (
                  <span className="text-xs text-green-600 font-medium whitespace-nowrap">
                    In Stock
                  </span>
                ) : (
                  <span className="text-xs text-red-600 font-medium whitespace-nowrap">
                    Out of Stock
                  </span>
                )}
              </div>

              <p className="text-xs text-gray-600 mt-1 line-clamp-2">
                {product.description}
              </p>

              <div className="flex items-center justify-between mt-2">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-bold text-gray-900">
                    ${product.price.toFixed(2)}
                  </span>
                  {product.original_price && (
                    <span className="text-xs text-gray-500 line-through">
                      ${product.original_price.toFixed(2)}
                    </span>
                  )}
                </div>
                <div className="text-xs text-gray-500">
                  Sizes: {product.sizes.slice(0, 3).join(', ')}
                  {product.sizes.length > 3 && '...'}
                </div>
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
