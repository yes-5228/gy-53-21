<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { parkingApi } from "../api/parking";
import StatusBadge from "../components/StatusBadge.vue";

const orders = ref([]);
const invoices = ref([]);
const message = ref("");
const form = reactive({
  order_id: "",
  buyer_name: "",
  tax_number: "",
  email: "",
});

const resendDialogVisible = ref(false);
const resending = ref(false);
const resendForm = reactive({
  invoice_id: null,
  email: "",
});
const resendMessage = ref("");

const paidOrders = computed(() => orders.value.filter((order) => order.status === "paid"));

async function loadData() {
  const [orderData, invoiceData] = await Promise.all([parkingApi.getOrders(), parkingApi.getInvoices()]);
  orders.value = orderData.items;
  invoices.value = invoiceData.items;
  if (!form.order_id && paidOrders.value[0]) form.order_id = paidOrders.value[0].id;
}

async function createInvoice() {
  message.value = "";
  try {
    await parkingApi.createInvoice(form);
    Object.assign(form, { order_id: "", buyer_name: "", tax_number: "", email: "" });
    await loadData();
    message.value = "电子发票已开具";
  } catch (err) {
    message.value = err.message;
  }
}

function openResendDialog(invoice) {
  resendForm.invoice_id = invoice.id;
  resendForm.email = invoice.last_sent_email || invoice.email;
  resendMessage.value = "";
  resendDialogVisible.value = true;
}

function closeResendDialog() {
  resendDialogVisible.value = false;
  resendForm.invoice_id = null;
  resendForm.email = "";
  resendMessage.value = "";
  resending.value = false;
}

async function handleResend() {
  if (!resendForm.email) {
    resendMessage.value = "请输入接收邮箱";
    return;
  }
  resending.value = true;
  resendMessage.value = "";
  try {
    const result = await parkingApi.resendInvoice(resendForm.invoice_id, { email: resendForm.email });
    resendMessage.value = result.message;
    await loadData();
    if (result.success) {
      setTimeout(closeResendDialog, 800);
    }
  } catch (err) {
    resendMessage.value = err.message;
  } finally {
    resending.value = false;
  }
}

onMounted(loadData);
</script>

<template>
  <div class="page-stack two-column">
    <section>
      <header class="page-header compact">
        <div>
          <h2>电子发票开具</h2>
          <p>选择已结算订单生成电子发票记录。</p>
        </div>
      </header>

      <form class="form-panel" @submit.prevent="createInvoice">
        <label>
          订单
          <select v-model="form.order_id" required>
            <option v-for="order in paidOrders" :key="order.id" :value="order.id">
              #{{ order.id }} {{ order.plate_number }} ¥{{ order.amount }}
            </option>
          </select>
        </label>
        <label>抬头名称<input v-model="form.buyer_name" required /></label>
        <label>税号<input v-model="form.tax_number" /></label>
        <label>接收邮箱<input v-model="form.email" type="email" required /></label>
        <button class="primary-button" type="submit">开具发票</button>
        <p v-if="message" class="hint-text">{{ message }}</p>
      </form>
    </section>

    <section class="table-section">
      <h3>发票记录</h3>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>发票号</th>
              <th>订单</th>
              <th>抬头</th>
              <th>金额</th>
              <th>状态</th>
              <th>最近发送</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="invoice in invoices" :key="invoice.id">
              <td>{{ invoice.invoice_no }}</td>
              <td>#{{ invoice.order_id }}</td>
              <td>{{ invoice.buyer_name }}</td>
              <td>¥{{ invoice.amount }}</td>
              <td><StatusBadge :status="invoice.status" /></td>
              <td>
                <div v-if="invoice.last_sent_status">
                  <StatusBadge :status="invoice.last_sent_status" />
                  <div class="send-info">
                    <span class="send-email">{{ invoice.last_sent_email }}</span>
                    <span class="send-time">{{ invoice.last_sent_at }}</span>
                  </div>
                </div>
                <span v-else class="muted">未发送</span>
              </td>
              <td>
                <button
                  class="small-button"
                  @click="openResendDialog(invoice)"
                  :disabled="invoice.status !== 'issued'"
                >
                  重发
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>

  <div v-if="resendDialogVisible" class="modal-overlay" @click.self="closeResendDialog">
    <div class="modal-dialog">
      <div class="modal-header">
        <h4>重发电子发票</h4>
        <button class="modal-close" @click="closeResendDialog">&times;</button>
      </div>
      <div class="modal-body">
        <label>
          接收邮箱
          <input v-model="resendForm.email" type="email" placeholder="请输入接收邮箱" required />
        </label>
        <p v-if="resendMessage" :class="resending ? 'hint-text' : 'hint-text'">{{ resendMessage }}</p>
      </div>
      <div class="modal-footer">
        <button class="secondary-button" @click="closeResendDialog" :disabled="resending">取消</button>
        <button class="primary-button" @click="handleResend" :disabled="resending">
          {{ resending ? "发送中..." : "确认发送" }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.send-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  margin-top: 4px;
}

.send-email {
  color: #52645d;
  font-size: 12px;
  font-weight: 500;
}

.send-time {
  color: #8b9992;
  font-size: 11px;
}

.modal-overlay {
  align-items: center;
  background: rgba(20, 40, 34, 0.5);
  display: flex;
  inset: 0;
  justify-content: center;
  position: fixed;
  z-index: 1000;
}

.modal-dialog {
  background: #ffffff;
  border-radius: 10px;
  box-shadow: 0 20px 60px rgba(20, 40, 34, 0.25);
  min-width: 380px;
  max-width: 90vw;
}

.modal-header {
  align-items: center;
  border-bottom: 1px solid #e5ece8;
  display: flex;
  justify-content: space-between;
  padding: 16px 20px;
}

.modal-header h4 {
  margin: 0;
  font-size: 16px;
}

.modal-close {
  background: none;
  border: none;
  color: #8b9992;
  cursor: pointer;
  font-size: 22px;
  line-height: 1;
  padding: 0 4px;
}

.modal-close:hover {
  color: #52645d;
}

.modal-body {
  padding: 20px;
}

.modal-footer {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  padding: 16px 20px;
  border-top: 1px solid #e5ece8;
}

button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
