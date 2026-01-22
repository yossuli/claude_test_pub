// 1. 単純な関数（引数1つ、戻り値あり）
function calculateArea(radius: number): number {
  return Math.PI * radius * radius;
}

// 2. 複数引数の関数
function formatUserName(firstName: string, lastName: string, title?: string): string {
  if (title) {
    return `${title} ${firstName} ${lastName}`;
  }
  return `${firstName} ${lastName}`;
}

// 3. オブジェクトを受け取る関数（ターゲット候補）
function processOrder(order: { id: number; items: string[]; total: number }): boolean {
  // 処理ロジック
  return order.total > 0 && order.items.length > 0;
}

// 4. 非同期関数
async function fetchUserData(userId: string): Promise<{ name: string; email: string } | null> {
  // APIコールのシミュレーション
  return { name: "John", email: "john@example.com" };
}
